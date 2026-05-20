import { StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { InfoCard } from "@/components/InfoCard";
import { Metric } from "@/components/Metric";
import { PrimaryButton } from "@/components/PrimaryButton";
import { Screen } from "@/components/Screen";
import { useLearning } from "@/state/LearningContext";
import { colors, spacing, typography } from "@/theme/tokens";

export default function ReportScreen() {
  const router = useRouter();
  const { report } = useLearning();

  return (
    <Screen>
      <View style={styles.header}>
        <Text style={styles.kicker}>Reporte de sesion</Text>
        <Text style={styles.title}>Buen trabajo. Ya tenemos una ruta clara para la siguiente practica.</Text>
      </View>

      <View style={styles.metrics}>
        <Metric label="Fluidez" value={`${report.fluencyScore}%`} />
        <Metric label="Listening" value={`${report.listeningScore}%`} />
        <Metric label="Confianza" value={`${report.confidenceScore}%`} />
      </View>

      {report.feedback.map((item) => (
        <InfoCard key={item.title} title={item.title}>
          <Text style={styles.original}>{item.original}</Text>
          <Text style={styles.improved}>{item.improved}</Text>
          <Text style={styles.explanation}>{item.explanation}</Text>
        </InfoCard>
      ))}

      <InfoCard title="Siguiente practica" tone="green" caption={report.nextPractice} />

      <PrimaryButton label="Volver al plan" onPress={() => router.push("/home")} />
    </Screen>
  );
}

const styles = StyleSheet.create({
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
  metrics: {
    flexDirection: "row",
    gap: spacing.sm
  },
  original: {
    color: colors.danger,
    fontSize: typography.body
  },
  improved: {
    color: colors.primaryDark,
    fontSize: typography.body,
    fontWeight: "800"
  },
  explanation: {
    color: colors.muted,
    fontSize: typography.small,
    lineHeight: 19
  }
});
