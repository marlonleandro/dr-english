import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { LearningProvider } from "@/state/LearningContext";
import { colors } from "@/theme/tokens";

export default function RootLayout() {
  return (
    <LearningProvider>
      <StatusBar style="dark" />
      <Stack
        screenOptions={{
          headerStyle: { backgroundColor: colors.canvas },
          headerShadowVisible: false,
          headerTintColor: colors.ink,
          headerTitleStyle: { fontWeight: "800" },
          contentStyle: { backgroundColor: colors.canvas }
        }}
      >
        <Stack.Screen name="index" options={{ headerShown: false }} />
        <Stack.Screen name="onboarding" options={{ title: "Perfil inicial" }} />
        <Stack.Screen name="home" options={{ title: "Dr. English" }} />
        <Stack.Screen name="session" options={{ title: "Sesion con profesor" }} />
        <Stack.Screen name="report" options={{ title: "Reporte" }} />
      </Stack>
    </LearningProvider>
  );
}
