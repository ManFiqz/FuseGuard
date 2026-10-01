import { useCallback, useEffect, useMemo, useState } from 'react';
import { FlatList, Modal, Pressable, RefreshControl, ScrollView, StyleSheet, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { CAUSE_OPTIONS } from '@/constants/causes';
import { Spacing } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { acknowledgeAlert, getAlerts, submitIncidentReport, type Alert } from '@/lib/api';

export default function AlertsScreen() {
  const theme = useTheme();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [reportAlertId, setReportAlertId] = useState<string | null>(null); // alert currently being resolved via report
  const [causeCategory, setCauseCategory] = useState('');
  const [narrative, setNarrative] = useState('');
  const [actionsTaken, setActionsTaken] = useState('');
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const load = useCallback(async () => {
    try {
      setError(null);
      setAlerts(await getAlerts('all'));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load alerts');
    }
  }, []);

  useEffect(() => {
    (async () => {
      await load();
      setLoading(false);
    })();
  }, [load]);

  async function onRefresh() {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }

  async function handleAcknowledge(id: string) {
    setBusyId(id);
    try {
      const updated = await acknowledgeAlert(id);
      setAlerts((prev) => prev.map((a) => (a.id === id ? updated : a)));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to acknowledge alert');
    } finally {
      setBusyId(null);
    }
  }

  function openReport(id: string) {
    setReportAlertId(id);
    setCauseCategory('');
    setNarrative('');
    setActionsTaken('');
    setFormError(null);
  }

  function closeReport() {
    setReportAlertId(null);
  }

  async function handleSubmitReport() {
    if (!reportAlertId) return;
    if (!causeCategory || !narrative.trim() || !actionsTaken.trim()) {
      setFormError('Cause category, narrative, and actions taken are all required.');
      return;
    }
    setSubmitting(true);
    setFormError(null);
    try {
      const { alert: updated } = await submitIncidentReport(reportAlertId, {
        causeCategory,
        narrative: narrative.trim(),
        actionsTaken: actionsTaken.trim(),
      });
      setAlerts((prev) => prev.map((a) => (a.id === updated.id ? updated : a)));
      setReportAlertId(null);
    } catch (err) {
      setFormError(err instanceof Error ? err.message : 'Failed to submit report');
    } finally {
      setSubmitting(false);
    }
  }

  // Open alerts first, then acknowledged, then resolved — most actionable on top.
  const sortedAlerts = useMemo(() => {
    const order: Record<Alert['status'], number> = { open: 0, acknowledged: 1, resolved: 2 };
    return [...alerts].sort((a, b) => order[a.status] - order[b.status]);
  }, [alerts]);

  const openCount = useMemo(() => alerts.filter((a) => a.status === 'open').length, [alerts]);
  const ackCount = useMemo(() => alerts.filter((a) => a.status === 'acknowledged').length, [alerts]);

  return (
    <ThemedView style={styles.container}>
      <SafeAreaView style={styles.safeArea}>
        <View style={styles.header}>
          <ThemedText type="title" style={styles.title}>
            Alerts
          </ThemedText>
          {!loading && alerts.length > 0 ? (
            <View style={styles.summaryRow}>
              <SummaryPill
                label={openCount > 0 ? `${openCount} open` : 'No open alerts'}
                tone={openCount > 0 ? 'danger' : 'success'}
              />
              {ackCount > 0 ? <SummaryPill label={`${ackCount} acknowledged`} tone="warning" /> : null}
            </View>
          ) : null}
        </View>

        {error ? (
          <ThemedView type="dangerMuted" style={styles.errorBanner}>
            <ThemedText type="small" themeColor="danger">
              {error}
            </ThemedText>
          </ThemedView>
        ) : null}

        <FlatList
          data={sortedAlerts}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={theme.textSecondary} />}
          ListEmptyComponent={
            !loading ? (
              <ThemedText type="small" themeColor="textSecondary" style={styles.empty}>
                No alerts.
              </ThemedText>
            ) : null
          }
          renderItem={({ item }) => (
            <AlertCard alert={item} busy={busyId === item.id} onAcknowledge={handleAcknowledge} onResolve={openReport} />
          )}
        />
      </SafeAreaView>

      <Modal visible={reportAlertId !== null} animationType="slide" transparent onRequestClose={closeReport}>
        <View style={styles.modalOverlay}>
          <ThemedView type="backgroundElement" style={[styles.modalCard, { borderColor: theme.border }]}>
            <ScrollView>
              <ThemedText type="title" style={styles.modalTitle}>
                File Incident Report
              </ThemedText>
              <ThemedText type="small" themeColor="textSecondary" style={styles.modalHint}>
                A report is required before this alert can be resolved.
              </ThemedText>

              <ThemedText type="smallBold" style={styles.fieldLabel}>
                Cause category
              </ThemedText>
              <View style={styles.causeGrid}>
                {CAUSE_OPTIONS.map((opt) => (
                  <Pressable
                    key={opt.value}
                    onPress={() => setCauseCategory(opt.value)}
                    style={[
                      styles.causeChip,
                      {
                        borderColor: theme.border,
                        backgroundColor: causeCategory === opt.value ? theme.success : 'transparent',
                      },
                    ]}>
                    <ThemedText type="small" style={{ color: causeCategory === opt.value ? '#FFFFFF' : undefined }}>
                      {opt.label}
                    </ThemedText>
                  </Pressable>
                ))}
              </View>

              <ThemedText type="smallBold" style={styles.fieldLabel}>
                Narrative
              </ThemedText>
              <TextInput
                value={narrative}
                onChangeText={setNarrative}
                placeholder="What happened, in sequence…"
                placeholderTextColor={theme.textSecondary}
                multiline
                style={[styles.textArea, { borderColor: theme.border, color: theme.text }]}
              />

              <ThemedText type="smallBold" style={styles.fieldLabel}>
                Actions taken
              </ThemedText>
              <TextInput
                value={actionsTaken}
                onChangeText={setActionsTaken}
                placeholder="Corrective steps performed…"
                placeholderTextColor={theme.textSecondary}
                multiline
                style={[styles.textArea, { borderColor: theme.border, color: theme.text }]}
              />

              {formError ? (
                <ThemedText type="small" themeColor="danger" style={styles.modalHint}>
                  {formError}
                </ThemedText>
              ) : null}

              <View style={styles.modalActions}>
                <Pressable
                  onPress={closeReport}
                  style={[styles.actionButton, styles.secondaryButton, { borderColor: theme.border }]}>
                  <ThemedText type="smallBold">Cancel</ThemedText>
                </Pressable>
                <Pressable
                  onPress={handleSubmitReport}
                  disabled={submitting}
                  style={[styles.actionButton, { backgroundColor: theme.success, opacity: submitting ? 0.6 : 1 }]}>
                  <ThemedText type="smallBold" style={{ color: '#FFFFFF' }}>
                    {submitting ? 'Submitting…' : 'Submit & Resolve'}
                  </ThemedText>
                </Pressable>
              </View>
            </ScrollView>
          </ThemedView>
        </View>
      </Modal>
    </ThemedView>
  );
}

function SummaryPill({ label, tone }: { label: string; tone?: 'danger' | 'success' | 'warning' }) {
  const theme = useTheme();
  const bg =
    tone === 'danger' ? theme.dangerMuted : tone === 'success' ? theme.successMuted : tone === 'warning' ? theme.warningMuted : theme.backgroundElement;
  const fg = tone === 'danger' ? theme.danger : tone === 'success' ? theme.success : tone === 'warning' ? theme.warning : theme.textSecondary;
  return (
    <View style={[styles.pill, { backgroundColor: bg }]}>
      <ThemedText type="smallBold" style={{ color: fg }}>
        {label}
      </ThemedText>
    </View>
  );
}

function severityTone(severity: string, theme: ReturnType<typeof useTheme>) {
  if (severity.toLowerCase() === 'critical') return { bg: theme.dangerMuted, fg: theme.danger };
  return { bg: theme.warningMuted, fg: theme.warning };
}

function statusLabel(status: Alert['status']) {
  if (status === 'open') return 'Open';
  if (status === 'acknowledged') return 'Acknowledged';
  return 'Resolved';
}

function AlertCard({
  alert,
  busy,
  onAcknowledge,
  onResolve,
}: {
  alert: Alert;
  busy: boolean;
  onAcknowledge: (id: string) => void;
  onResolve: (id: string) => void;
}) {
  const theme = useTheme();
  const sev = severityTone(alert.severity, theme);
  const resolved = alert.status === 'resolved';

  return (
    <ThemedView type="backgroundElement" style={[styles.card, { borderColor: theme.border, opacity: resolved ? 0.65 : 1 }]}>
      <View style={styles.cardTopRow}>
        <View style={[styles.severityBadge, { backgroundColor: sev.bg }]}>
          <ThemedText type="smallBold" style={{ color: sev.fg }}>
            {alert.severity}
          </ThemedText>
        </View>
        <ThemedText type="small" themeColor="textSecondary">
          {alert.time}
        </ThemedText>
      </View>

      <ThemedText type="default" style={styles.alertTitle}>
        {alert.title}
      </ThemedText>

      <ThemedText type="small" themeColor="textSecondary">
        Room {alert.room}
        {alert.breaker ? ` · ${alert.breaker}` : ''} · {alert.id}
      </ThemedText>

      {alert.summary ? <ThemedText type="small" style={styles.summary}>{alert.summary}</ThemedText> : null}

      <View style={styles.cardBottomRow}>
        <View style={[styles.statusPill, { backgroundColor: theme.backgroundSelected }]}>
          <ThemedText type="small" themeColor="textSecondary">
            {statusLabel(alert.status)}
          </ThemedText>
        </View>

        {!resolved ? (
          <View style={styles.actions}>
            {alert.status === 'open' ? (
              <Pressable
                onPress={() => onAcknowledge(alert.id)}
                disabled={busy}
                style={({ pressed }) => [
                  styles.actionButton,
                  styles.secondaryButton,
                  { borderColor: theme.border, opacity: pressed || busy ? 0.6 : 1 },
                ]}>
                <ThemedText type="smallBold">Acknowledge</ThemedText>
              </Pressable>
            ) : null}
            <Pressable
              onPress={() => onResolve(alert.id)}
              disabled={busy}
              style={({ pressed }) => [
                styles.actionButton,
                { backgroundColor: theme.success, opacity: pressed || busy ? 0.6 : 1 },
              ]}>
              <ThemedText type="smallBold" style={{ color: '#FFFFFF' }}>
                File Report
              </ThemedText>
            </Pressable>
          </View>
        ) : null}
      </View>
    </ThemedView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  safeArea: { flex: 1, paddingHorizontal: Spacing.four },
  header: { marginTop: Spacing.three, marginBottom: Spacing.three, gap: Spacing.two },
  title: { fontSize: 32, lineHeight: 38 },
  summaryRow: { flexDirection: 'row', gap: Spacing.two },
  pill: {
    paddingHorizontal: Spacing.three,
    paddingVertical: Spacing.one,
    borderRadius: 999,
  },
  errorBanner: {
    borderRadius: Spacing.two,
    padding: Spacing.three,
    marginBottom: Spacing.three,
  },
  list: { gap: Spacing.two, paddingBottom: Spacing.six },
  empty: { textAlign: 'center', marginTop: Spacing.six },
  card: {
    borderRadius: Spacing.three,
    borderWidth: 1,
    padding: Spacing.three,
    marginBottom: Spacing.two,
    gap: Spacing.one,
  },
  cardTopRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  severityBadge: {
    paddingHorizontal: Spacing.two,
    paddingVertical: 4,
    borderRadius: 999,
  },
  alertTitle: { fontWeight: '600', marginTop: Spacing.one },
  summary: { marginTop: Spacing.one },
  cardBottomRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: Spacing.two,
  },
  statusPill: {
    paddingHorizontal: Spacing.two,
    paddingVertical: 4,
    borderRadius: 999,
  },
  actions: {
    flexDirection: 'row',
    gap: Spacing.two,
  },
  actionButton: {
    borderRadius: Spacing.two,
    paddingHorizontal: Spacing.three,
    paddingVertical: Spacing.two,
  },
  secondaryButton: {
    borderWidth: 1,
    backgroundColor: 'transparent',
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'flex-end',
  },
  modalCard: {
    maxHeight: '85%',
    borderTopLeftRadius: Spacing.four,
    borderTopRightRadius: Spacing.four,
    borderWidth: 1,
    padding: Spacing.four,
  },
  modalTitle: { fontSize: 22, marginBottom: Spacing.one },
  modalHint: { marginBottom: Spacing.three },
  fieldLabel: { marginTop: Spacing.three, marginBottom: Spacing.two },
  causeGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.two },
  causeChip: {
    borderWidth: 1,
    borderRadius: 999,
    paddingHorizontal: Spacing.three,
    paddingVertical: Spacing.one,
  },
  textArea: {
    borderWidth: 1,
    borderRadius: Spacing.two,
    padding: Spacing.three,
    minHeight: 80,
    textAlignVertical: 'top',
  },
  modalActions: {
    flexDirection: 'row',
    justifyContent: 'flex-end',
    gap: Spacing.two,
    marginTop: Spacing.four,
    marginBottom: Spacing.three,
  },
});
