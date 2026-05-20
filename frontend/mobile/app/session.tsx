import { useState } from "react";
import { StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { InfoCard } from "@/components/InfoCard";
import { PrimaryButton } from "@/components/PrimaryButton";
import { Screen } from "@/components/Screen";
import { createSessionReport } from "@/services/tutorApi";
import { useLearning } from "@/state/LearningContext";
import { colors, radii, spacing, typography } from "@/theme/tokens";

export default function SessionScreen() {
  const router = useRouter();
  const { profile, updateReport } = useLearning();
  const [isListening, setIsListening] = useState(false);
  const [isFinishing, setIsFinishing] = useState(false);

  async function finishSession() {
    setIsFinishing(true);
    const report = await createSessionReport(profile);
    updateReport(report);
    setIsFinishing(false);
    router.push("/report");
  }

  return (
    <Screen scroll={false}>
      <View style={styles.container}>
        <View style={styles.header}>
          <Text style={styles.kicker}>Profesor IA</Text>
          <Text style={styles.title}>Hoy practicaremos una conversacion real sobre {profile.role || "tu trabajo"}.</Text>
          <Text style={styles.copy}>
            Dr. English hablara en ingles y usara {profile.nativeLanguage} solo si necesitas desbloquear una idea o entender un error.
          </Text>
        </View>

        <View style={[styles.voiceOrb, isListening && styles.voiceOrbActive]}>
          <Text style={styles.voiceState}>{isListening ? "Escuchando" : "Listo"}</Text>
          <Text style={styles.voiceHint}>{isListening ? "Responde con calma. Puedes equivocarte." : "Toca para simular microfono"}</Text>
        </View>

        <InfoCard title="Prompt de apertura" tone="blue" caption={`Tell me about your role as ${profile.role || "a professional"} and one task you do every week.`} />

        <View style={styles.actions}>
          <PrimaryButton label={isListening ? "Pausar practica" : "Empezar practica"} onPress={() => setIsListening((value) => !value)} />
          <PrimaryButton label={isFinishing ? "Preparando reporte..." : "Finalizar y evaluar"} tone="secondary" onPress={finishSession} />
        </View>
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "space-between",
    gap: spacing.lg
  },
  header: {
    gap: spacing.sm
  },
  kicker: {
    color: colors.primary,
    fontSize: typography.small,
    fontWeight: "800",
    textTransform: "uppercase"
  },
  title: {
    color: colors.ink,
    fontSize: 28,
    lineHeight: 34,
    fontWeight: "900"
  },
  copy: {
    color: colors.muted,
    fontSize: typography.body,
    lineHeight: 24
  },
  voiceOrb: {
    alignSelf: "center",
    width: 220,
    height: 220,
    borderRadius: 110,
    borderWidth: 1,
    borderColor: colors.line,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
    padding: spacing.lg,
    gap: spacing.sm
  },
  voiceOrbActive: {
    borderColor: colors.primary,
    backgroundColor: colors.softGreen
  },
  voiceState: {
    color: colors.ink,
    fontSize: typography.heading,
    fontWeight: "900"
  },
  voiceHint: {
    color: colors.muted,
    fontSize: typography.small,
    lineHeight: 18,
    textAlign: "center"
  },
  actions: {
    gap: spacing.sm,
    borderRadius: radii.md
  }
});
