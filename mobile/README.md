# Kode Pulse app (iPhone, Android, web)

Run it (from this `mobile` folder):

    npm install
    npx expo start

Then press `w` for the browser, or scan the QR code with the Expo Go app on your phone.
The app talks to https://www.usekodepulse.com by default. To point it at a local server instead:

    EXPO_PUBLIC_API_URL=http://localhost:8000 npx expo start
