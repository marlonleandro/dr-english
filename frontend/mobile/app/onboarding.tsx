import { useState } from "react";
import { Alert, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { Field } from "@/components/Field";
import { InfoCard } from "@/components/InfoCard";
import { PrimaryButton } from "@/components/PrimaryButton";
import { Screen } from "@/components/Screen";
import { createLearningPlan } from "@/services/tutorApi";
import { useLearning } from "@/state/LearningContext";
import { colors, spacing, typography } from "@/theme/tokens";
import { LearnerProfile } from "@/types/learning";

export default function OnboardingScreen() {
  const router = useRouter();
  const { profile, updateProfile, updatePlan } = useLearning();
  const [draft, setDraft] = useState(profile);
  const [isLoading, setIsLoading] = useState(false);

  function patchProfile(value: Partial<LearnerProfile>) {
    setDraft((current) => ({ ...current, ...value }));
  }

  async function handleContinue() {
    if (!draft.name.trim() || !draft.profession.trim() || !draft.role.trim()) {
      Alert.alert("Faltan datos", "Completa tu nombre, profesion y rol para crear tu plan.");
      return;
    }

    setIsLoading(true);
    const normalizedProfile = {
      ...draft,
      hobbies: draft.preferredTopics
        .split(",")
        .map((topic) => topic.trim())
        .filter(Boolean)
    };
    const plan = await createLearningPlan(normalizedProfile);
    updateProfile(normalizedProfile);
    updatePlan(plan);
    setIsLoading(false);
    router.push("/home");
  }

  return (
    <Screen>
      <View style={styles.hero}>
        <Text style={styles.kicker}>Dr. English</Text>
        <Text style={styles.title}>Tu profesor IA para hablar ingles con seguridad profesional.</Text>
        <Text style={styles.copy}>
          Personalizaremos tus sesiones segun tu profesion, nivel, idioma nativo y temas que de verdad usas.
        </Text>
      </View>

      <InfoCard title="Datos de aprendizaje" caption="Usaremos esto para ajustar velocidad, correcciones y temas.">
        <Field label="Nombre" value={draft.name} onChangeText={(name) => patchProfile({ name })} placeholder="Ej. Maria" />
        <Field label="Edad" value={draft.age} onChangeText={(age) => patchProfile({ age })} keyboardType="number-pad" placeholder="Ej. 34" />
        <Field label="Idioma nativo" value={draft.nativeLanguage} onChangeText={(nativeLanguage) => patchProfile({ nativeLanguage })} />
        <Field label="Nivel actual CEFR" value={draft.currentLevel} onChangeText={(currentLevel) => patchProfile({ currentLevel: currentLevel.toUpperCase() as LearnerProfile["currentLevel"] })} placeholder="A1, A2, B1..." />
      </InfoCard>

      <InfoCard title="Contexto profesional" tone="blue">
        <Field label="Profesion" value={draft.profession} onChangeText={(profession) => patchProfile({ profession })} placeholder="Ej. Ingeniera de software" />
        <Field label="Industria" value={draft.industry} onChangeText={(industry) => patchProfile({ industry })} placeholder="Ej. Fintech" />
        <Field label="Rol actual" value={draft.role} onChangeText={(role) => patchProfile({ role })} placeholder="Ej. Backend developer" />
        <Field label="Vocabulario tecnico clave" value={draft.technicalVocabulary} onChangeText={(technicalVocabulary) => patchProfile({ technicalVocabulary })} placeholder="APIs, bugs, deployments..." />
      </InfoCard>

      <InfoCard title="Temas personales" tone="amber" caption="Los hobbies hacen que practicar sea menos intimidante.">
        <Field label="Hobbies o temas favoritos" value={draft.preferredTopics} onChangeText={(preferredTopics) => patchProfile({ preferredTopics })} placeholder="Musica, viajes, tecnologia" />
        <Field label="Temas que prefieres evitar" value={draft.avoidedTopics} onChangeText={(avoidedTopics) => patchProfile({ avoidedTopics })} placeholder="Opcional" />
      </InfoCard>

      <PrimaryButton label={isLoading ? "Creando plan..." : "Crear mi plan"} onPress={handleContinue} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  hero: {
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
    fontSize: typography.title,
    lineHeight: 38,
    fontWeight: "900"
  },
  copy: {
    color: colors.muted,
    fontSize: typography.body,
    lineHeight: 24
  }
});
