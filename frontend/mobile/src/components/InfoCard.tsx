import { PropsWithChildren } from "react";
import { StyleSheet, Text, View } from "react-native";
import { colors, radii, spacing, typography } from "@/theme/tokens";

type InfoCardProps = PropsWithChildren<{
  title: string;
  caption?: string;
  tone?: "green" | "blue" | "amber" | "plain";
}>;

export function InfoCard({ title, caption, tone = "plain", children }: InfoCardProps) {
  return (
    <View style={[styles.card, tone === "green" && styles.green, tone === "blue" && styles.blue, tone === "amber" && styles.amber]}>
      <Text style={styles.title}>{title}</Text>
      {caption ? <Text style={styles.caption}>{caption}</Text> : null}
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    borderRadius: radii.md,
    borderWidth: 1,
    borderColor: colors.line,
    backgroundColor: colors.surface,
    padding: spacing.md,
    gap: spacing.sm
  },
  green: {
    backgroundColor: colors.softGreen
  },
  blue: {
    backgroundColor: colors.softBlue
  },
  amber: {
    backgroundColor: colors.softAmber
  },
  title: {
    color: colors.ink,
    fontSize: typography.body,
    fontWeight: "800"
  },
  caption: {
    color: colors.muted,
    fontSize: typography.small,
    lineHeight: 19
  }
});
