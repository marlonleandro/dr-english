import { StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { InfoCard } from "@/components/InfoCard";
import { Metric } from "@/components/Metric";
import { PrimaryButton } from "@/components/PrimaryButton";
import { Screen } from "@/components/Screen";
import { useLearning } from "@/state/LearningContext";
import { colors, spacing, typography } from "@/theme/tokens";

export default function HomeScreen() {
  const router = useRouter();
  const { profile, plan } = useLearning();
  const firstModule = plan.modules[0];

  return (
    <Screen>
      <View style={styles.header}>
        <Text style={styles.greeting}>Hola, {profile.name || "profesional"}</Text>
        <Text style={styles.title}>Plan de fluidez para {profile.profession || "tu profesion"}</Text>
        <Text style={styles.copy}>{plan.summary}</Text>
      </View>

      <View style={styles.metrics}>
        <Metric label="Nivel estimado" value={plan.cefrEstimate} />
        <Metric label="Confianza" value={`${plan.confidence}%`} />
        <Metric label="Min/semana" value={profile.weeklyMinutes} />
      </View>

      <InfoCard title={`Semana ${firstModule.week}: ${firstModule.title}`} tone="green">
        <Text style={styles.cardText}>{firstModule.speakingGoal}</Text>
        <Text style={styles.cardText}>{firstModule.listeningGoal}</Text>
      </InfoCard>

      <InfoCard title="Escenario profesional" caption={firstModule.professionalScenario} />
      <InfoCard title="Practica con tus intereses" caption={firstModule.hobbyPrompt} tone="amber" />

      <PrimaryButton label="Iniciar sesion de voz" onPress={() => router.push("/session")} />
      <PrimaryButton label="Editar perfil" tone="quiet" onPress={() => router.push("/onboarding")} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  header: {
    gap: spacing.sm
  },
  greeting: {
    color: colors.primary,
    fontSize: typography.small,
    fontWeight: "800"
  },
  title: {
    color: colors.ink,
    fontSize: typography.title,
    lineHeight: 38,
    fontWeight: "900"
  },
  copy: {
    color: colors.muted,
    fontSize: typography.body,
    lineHeight: 24
  },
  metrics: {
    flexDirection: "row",
    gap: spacing.sm
  },
  cardText: {
    color: colors.ink,
    fontSize: typography.body,
    lineHeight: 23
  }
});
