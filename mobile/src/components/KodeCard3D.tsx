import { LinearGradient } from 'expo-linear-gradient';
import { useEffect, useMemo, useRef } from 'react';
import { PanResponder, StyleSheet, Text, View } from 'react-native';
import Animated, {
  Easing, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withSpring, withTiming,
} from 'react-native-reanimated';

import { subtitle } from '@/lib/format';
import { colors, font } from '@/lib/theme';

export type CardFace = 'front' | 'back';

type Props = {
  name: string;
  title?: string | null;
  company?: string | null;
  width: number;
  face?: CardFace;
  onFaceChange?: (f: CardFace) => void;
  /** Lets the person swipe the card around. */
  interactive?: boolean;
  /** Gentle floating motion. */
  float?: boolean;
  /** Static tilt in degrees, for the hero look in your mockups. */
  tiltX?: number;
  tiltZ?: number;
  /** Draws the blue orbit ring around the card (Home screen). */
  orbit?: boolean;
};

const faceFor = (turns: number): CardFace => (Math.abs(turns) % 2 === 1 ? 'back' : 'front');

/** A matte black business card that floats and flips in 3D. Front shows KODE, back shows the person. */
export default function KodeCard3D({
  name, title, company, width, face = 'front', onFaceChange, interactive = true, float = true,
  tiltX = 8, tiltZ = -5, orbit = false,
}: Props) {
  const height = width / 1.586;
  const rot = useSharedValue(face === 'back' ? 180 : 0);
  const bob = useSharedValue(0);
  const startRot = useRef(0);
  const shown = useRef<CardFace>(face);

  useEffect(() => {
    if (!float) return;
    bob.value = withRepeat(
      withSequence(
        withTiming(-7, { duration: 2400, easing: Easing.inOut(Easing.sin) }),
        withTiming(5, { duration: 2400, easing: Easing.inOut(Easing.sin) }),
      ), -1, false);
  }, [float, bob]);

  // If the parent changes the face (the Front/Back switch), turn the card to match.
  useEffect(() => {
    if (face === shown.current) return;
    shown.current = face;
    const turns = Math.round(rot.value / 180);
    const target = faceFor(turns) === face ? turns : turns + 1;
    rot.value = withSpring(target * 180, { damping: 16, stiffness: 110 });
  }, [face, rot]);

  const pan = useMemo(() => PanResponder.create({
    onStartShouldSetPanResponder: () => false,
    onMoveShouldSetPanResponder: (_, g) => interactive && Math.abs(g.dx) > 6 && Math.abs(g.dx) > Math.abs(g.dy),
    onPanResponderGrant: () => { startRot.current = rot.value; rot.value = rot.value; },
    onPanResponderMove: (_, g) => { rot.value = startRot.current + g.dx * 0.55; },
    onPanResponderRelease: (_, g) => {
      const turns = Math.round((rot.value + g.vx * 80) / 180);
      rot.value = withSpring(turns * 180, { damping: 15, stiffness: 110 });
      const f = faceFor(turns);
      if (f !== shown.current) { shown.current = f; onFaceChange?.(f); }
    },
  }), [interactive, onFaceChange, rot]);

  const floatStyle = useAnimatedStyle(() => ({ transform: [{ translateY: bob.value }, { rotateZ: `${tiltZ}deg` }] }));
  const frontStyle = useAnimatedStyle(() => ({ transform: [{ perspective: 1200 }, { rotateX: `${tiltX}deg` }, { rotateY: `${rot.value}deg` }] }));
  const backStyle = useAnimatedStyle(() => ({ transform: [{ perspective: 1200 }, { rotateX: `${tiltX}deg` }, { rotateY: `${rot.value + 180}deg` }] }));
  const shadowStyle = useAnimatedStyle(() => ({ transform: [{ scaleX: 1 - Math.abs(Math.sin((rot.value * Math.PI) / 180)) * 0.35 }, { translateY: -bob.value * 0.4 }] }));

  const ringRx = width * 0.62;
  const ringRy = width * 0.17;

  return (
    <View style={{ width, height: height + 70, alignItems: 'center' }} {...pan.panHandlers}>
      {orbit && (
        <View pointerEvents="none" style={[styles.ringBox, { top: height * 0.5 - ringRy, width: ringRx * 2, height: ringRy * 2, left: (width - ringRx * 2) / 2 }]}>
          <View style={{ width: ringRx * 2, height: ringRy * 2, borderRadius: ringRy, borderWidth: 1.2, borderColor: colors.blue, opacity: 0.85 }} />
        </View>
      )}

      <Animated.View style={[{ width, height }, floatStyle]}>
        {/* front */}
        <Animated.View accessibilityLabel="KODE card front" style={[styles.face, { borderRadius: width * 0.055 }, frontStyle]}>
          <LinearGradient colors={['#26262B', '#121214']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.center}>
            <Text style={{ fontFamily: font.wordmarkThin, fontSize: width * 0.105, letterSpacing: width * 0.075, color: '#fff', marginRight: -width * 0.075 }}>KODE</Text>
            <View style={[styles.dot, { right: width * 0.06, bottom: width * 0.06 }]} />
          </LinearGradient>
        </Animated.View>

        {/* back */}
        <Animated.View accessibilityLabel={`${name}'s contact details`} style={[styles.face, { borderRadius: width * 0.055 }, backStyle]}>
          <LinearGradient colors={['#FFFFFF', '#E6E8EF']} style={[styles.backFill, { padding: width * 0.075 }]}>
            <Text style={{ fontFamily: font.wordmark, fontSize: width * 0.042, letterSpacing: width * 0.03, color: colors.ink }}>KODE</Text>
            <View>
              <Text numberOfLines={1} style={{ fontFamily: font.display, fontSize: width * 0.07, color: colors.ink }}>{name}</Text>
              <Text numberOfLines={2} style={{ fontFamily: font.body, fontSize: width * 0.04, color: colors.muted, marginTop: 4 }}>
                {subtitle(title, company)}
              </Text>
            </View>
          </LinearGradient>
        </Animated.View>
      </Animated.View>

      {orbit && (
        <View pointerEvents="none" style={[styles.ringBox, { top: height * 0.5, width: ringRx * 2, height: ringRy, left: (width - ringRx * 2) / 2, overflow: 'hidden' }]}>
          <View style={{ marginTop: -ringRy, width: ringRx * 2, height: ringRy * 2, borderRadius: ringRy, borderWidth: 1.2, borderColor: colors.blue }} />
        </View>
      )}

      {/* ground shadow: stacked ellipses fake a soft blur on every platform */}
      <Animated.View pointerEvents="none" style={[styles.shadowWrap, { width: width * 0.7, top: height + 30 }, shadowStyle]}>
        <View style={{ width: width * 0.62, height: 6, borderRadius: 999, backgroundColor: 'transparent', boxShadow: '0px 14px 20px 6px rgba(17,17,20,0.16)' }} />
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  face: { ...StyleSheet.absoluteFill, overflow: 'hidden', backfaceVisibility: 'hidden' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  backFill: { flex: 1, justifyContent: 'space-between' },
  dot: { position: 'absolute', width: 7, height: 7, borderRadius: 4, backgroundColor: colors.blue },
  ringBox: { position: 'absolute', transform: [{ rotate: '-14deg' }] },
  shadowWrap: { position: 'absolute', alignItems: 'center', justifyContent: 'center' },
});
