import { TabList, Tabs, TabSlot, TabTrigger } from 'expo-router/ui';

import { Connect, Item, useBarStyle } from '@/components/TabBar';

// The triggers must sit directly in this file: expo-router reads them from the tree below <Tabs>.
export default function TabsLayout() {
  const bar = useBarStyle();
  return (
    <Tabs>
      <TabSlot />
      <TabList style={bar}>
        <TabTrigger name="index" href="/" asChild><Item label="Home" icon="home-outline" iconActive="home" /></TabTrigger>
        <TabTrigger name="card" href="/card" asChild><Item label="My Card" icon="card-outline" iconActive="card" /></TabTrigger>
        <TabTrigger name="connect" href="/connect" asChild><Connect /></TabTrigger>
        <TabTrigger name="network" href="/network" asChild><Item label="Network" icon="people-outline" iconActive="people" /></TabTrigger>
        <TabTrigger name="profile" href="/profile" asChild><Item label="Profile" icon="person-outline" iconActive="person" /></TabTrigger>
      </TabList>
    </Tabs>
  );
}
