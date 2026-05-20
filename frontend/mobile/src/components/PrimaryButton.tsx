import { Pressable, StyleSheet, Text } from "react-native";
import { colors, radii, spacing, typography } from "@/theme/tokens";

type PrimaryButtonProps = {
  label: string;
  onPress: () => void;
  tone?: "primary" | "secondary" | "quiet";
};

export function PrimaryButton({ label, onPress, tone = "primary" }: PrimaryButtonProps) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [
        styles.button,
        tone === "secondary" && styles.secondary,
        tone === "quiet" && styles.quiet,
        pressed && styles.pressed
      ]}
    >
      <Text style={[styles.label, tone === "quiet" && styles.quietLabel]}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: {
    minHeight: 52,
    borderRadius: radii.md,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: spacing.md,
    backgroundColor: colors.primary
  },
  secondary: {
    backgroundColor: colors.secondary
  },
  quiet: {
    backgroundColor: colors.softGreen
  },
  pressed: {
    opacity: 0.78
  },
  label: {
    color: colors.surface,
    fontSize: typography.body,
    fontWeight: "700"
  },
  quietLabel: {
    color: colors.primaryDark
  }
});
