import { useCallback, useEffect, useMemo, useState } from 'react';
import { Alert, Modal, Pressable, RefreshControl, ScrollView, SectionList, StyleSheet, View } from 'react-native';
import { useAuth } from '@/lib/auth-context';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { CAUSE_LABELS } from '@/constants/causes';
import { Spacing } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { getBreakerHistory, getRooms, type BreakerHistoryReport, type Room, type RoomBreaker } from '@/lib/api';

type FloorSection = {
  title: string;
  data: Room[];
};

export default function RoomsScreen() {
  const theme = useTheme();
  const { logout } = useAuth();

  async function handleLogout() {
    Alert.alert('Logout', 'Are you sure you want to log out?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Logout',
        style: 'destructive',
        onPress: async () => {
          await logout();
        },
      },
    ]);
  }

  const [rooms, setRooms] = useState<Room[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedRoom, setSelectedRoom] = useState<Room | null>(null);

  const load = useCallback(async () => {
    try {
      setError(null);
      setRooms(await getRooms());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load rooms');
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

  const trippedCount = useMemo(() => rooms.filter((r) => r.status === 'Tripped').length, [rooms]);

  const sections = useMemo<FloorSection[]>(() => {
    const byFloor = new Map<number, Room[]>();
    for (const room of rooms) {
      const list = byFloor.get(room.floor) ?? [];
      list.push(room);
      byFloor.set(room.floor, list);
    }
    return Array.from(byFloor.entries())
      .sort(([a], [b]) => a - b)
      .map(([floor, data]) => ({ title: `Floor ${floor}`, data }));
  }, [rooms]);

  return (
    <ThemedView style={styles.container}>
      <SafeAreaView style={styles.safeArea}>
        <View style={styles.header}>
          <View style={styles.headerTop}>
            <ThemedText type="title" style={styles.title}>
              Rooms
            </ThemedText>
            <Pressable
  onPress={handleLogout}
  style={{
    backgroundColor: '#dc2626',
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: 8,
  }}
  hitSlop={8}>
  <ThemedText type="smallBold" style={{ color: '#ffffff' }}>
    Logout
  </ThemedText>
</Pressable>
          </View>
          {!loading && rooms.length > 0 ? (
            <View style={styles.summaryRow}>
              <SummaryPill label={`${rooms.length} rooms`} />
              <SummaryPill
                label={trippedCount > 0 ? `${trippedCount} tripped` : 'All normal'}
                tone={trippedCount > 0 ? 'danger' : 'success'}
              />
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

        <SectionList
          sections={sections}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          stickySectionHeadersEnabled={false}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={theme.textSecondary} />}
          ListEmptyComponent={
            !loading ? (
              <ThemedText type="small" themeColor="textSecondary" style={styles.empty}>
                No rooms found.
              </ThemedText>
            ) : null
          }
          renderSectionHeader={({ section }) => (
            <ThemedText type="smallBold" themeColor="textSecondary" style={styles.sectionHeader}>
              {section.title.toUpperCase()}
            </ThemedText>
          )}
          renderItem={({ item }) => <RoomCard room={item} onPress={() => setSelectedRoom(item)} />}
        />
      </SafeAreaView>

      <Modal
        visible={selectedRoom !== null}
        animationType="slide"
        transparent
        onRequestClose={() => setSelectedRoom(null)}>
        {selectedRoom ? (
          <RoomDetailModal room={selectedRoom} onClose={() => setSelectedRoom(null)} />
        ) : null}
      </Modal>
    </ThemedView>
  );
}

function RoomDetailModal({ room, onClose }: { room: Room; onClose: () => void }) {
  const theme = useTheme();
  const isTripped = room.status === 'Tripped';
  const [historyBreaker, setHistoryBreaker] = useState<string | null>(null);
  const [history, setHistory] = useState<BreakerHistoryReport[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  useEffect(() => {
    if (!historyBreaker) {
      setHistory([]);
      return;
    }
    let mounted = true;
    setHistoryLoading(true);
    getBreakerHistory(room.id, historyBreaker)
      .then((data) => {
        if (mounted) setHistory(data.reports ?? []);
      })
      .catch(() => {
        if (mounted) setHistory([]);
      })
      .finally(() => {
        if (mounted) setHistoryLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [room.id, historyBreaker]);

  function selectBreaker(label: string) {
    setHistoryBreaker((prev) => (prev === label ? null : label));
  }

  return (
    <View style={modalStyles.overlay}>
      <ThemedView type="backgroundElement" style={[modalStyles.card, { borderColor: theme.border }]}>
        <ScrollView>
          <View style={modalStyles.header}>
            <View style={{ flex: 1 }}>
              <ThemedText type="title" style={modalStyles.title}>
                Room {room.id}
              </ThemedText>
              <ThemedText type="small" themeColor="textSecondary">
                Floor {room.floor} &middot; {room.name}
              </ThemedText>
            </View>
            <View
              style={[
                styles.statusBadge,
                { backgroundColor: isTripped ? theme.dangerMuted : theme.successMuted },
              ]}>
              <View style={[styles.statusDot, { backgroundColor: isTripped ? theme.danger : theme.success }]} />
              <ThemedText type="smallBold" style={{ color: isTripped ? theme.danger : theme.success }}>
                {room.status}
              </ThemedText>
            </View>
          </View>

          <ThemedText type="smallBold" style={modalStyles.fieldLabel}>
            Breaker panel
          </ThemedText>
          <ThemedText type="small" themeColor="textSecondary" style={modalStyles.hint}>
            Tap a breaker to view its maintenance history.
          </ThemedText>
          <View style={modalStyles.breakerGrid}>
            {room.breakers.map((breaker) => (
              <Pressable key={breaker.id} onPress={() => selectBreaker(breaker.id)}>
                <BreakerCard breaker={breaker} selected={historyBreaker === breaker.id} />
              </Pressable>
            ))}
          </View>

          {historyBreaker ? (
            <View style={[modalStyles.historyPanel, { borderColor: theme.border }]}>
              <ThemedText type="smallBold" style={modalStyles.fieldLabel}>
                Maintenance History &mdash; {historyBreaker}
              </ThemedText>
              {historyLoading ? (
                <ThemedText type="small" themeColor="textSecondary" style={modalStyles.hint}>
                  Loading history&hellip;
                </ThemedText>
              ) : history.length === 0 ? (
                <ThemedText type="small" themeColor="textSecondary" style={modalStyles.hint}>
                  No incident reports recorded for this breaker yet.
                </ThemedText>
              ) : (
                history.map((r) => <HistoryRow key={r.id} report={r} />)
              )}
            </View>
          ) : null}

          <Pressable
            onPress={onClose}
            style={[modalStyles.actionButton, modalStyles.secondaryButton, { borderColor: theme.border }]}>
            <ThemedText type="smallBold">Close</ThemedText>
          </Pressable>
        </ScrollView>
      </ThemedView>
    </View>
  );
}

const STATUS_TONE: Record<BreakerHistoryReport['status'], 'danger' | 'success' | 'warning'> = {
  pending_review: 'warning',
  approved: 'success',
  rejected: 'danger',
};

const STATUS_LABEL: Record<BreakerHistoryReport['status'], string> = {
  pending_review: 'Pending Review',
  approved: 'Approved',
  rejected: 'Rejected',
};

function HistoryRow({ report }: { report: BreakerHistoryReport }) {
  const theme = useTheme();
  const tone = STATUS_TONE[report.status];
  const fg = tone === 'danger' ? theme.danger : tone === 'success' ? theme.success : theme.warning;

  return (
    <View style={[modalStyles.historyRow, { borderColor: theme.border }]}>
      <View style={modalStyles.historyRowTop}>
        <ThemedText type="smallBold">{CAUSE_LABELS[report.causeCategory] ?? report.causeCategory}</ThemedText>
        <ThemedText type="small" themeColor="textSecondary">
          {report.submittedAt}
        </ThemedText>
      </View>
      <ThemedText type="small" themeColor="textSecondary" style={modalStyles.historyNarrative}>
        {report.narrative}
      </ThemedText>
      <View style={modalStyles.historyRowBottom}>
        <ThemedText type="small" themeColor="textSecondary">
          By {report.submittedBy ?? 'Unknown'}
        </ThemedText>
        <ThemedText type="smallBold" style={{ color: fg }}>
          {STATUS_LABEL[report.status]}
        </ThemedText>
      </View>
    </View>
  );
}

function SummaryPill({ label, tone }: { label: string; tone?: 'danger' | 'success' }) {
  const theme = useTheme();
  const bg = tone === 'danger' ? theme.dangerMuted : tone === 'success' ? theme.successMuted : theme.backgroundElement;
  const fg = tone === 'danger' ? theme.danger : tone === 'success' ? theme.success : theme.textSecondary;
  return (
    <View style={[styles.pill, { backgroundColor: bg }]}>
      <ThemedText type="smallBold" style={{ color: fg }}>
        {label}
      </ThemedText>
    </View>
  );
}

function RoomCard({ room, onPress }: { room: Room; onPress: () => void }) {
  const theme = useTheme();
  const isTripped = room.status === 'Tripped';

  return (
    <Pressable onPress={onPress}>
    <ThemedView type="backgroundElement" style={[styles.card, { borderColor: theme.border }]}>
      <View style={styles.cardHeader}>
        <ThemedText type="default" style={styles.roomName}>
          {room.name}
        </ThemedText>
        <View
          style={[
            styles.statusBadge,
            { backgroundColor: isTripped ? theme.dangerMuted : theme.successMuted },
          ]}>
          <View style={[styles.statusDot, { backgroundColor: isTripped ? theme.danger : theme.success }]} />
          <ThemedText type="smallBold" style={{ color: isTripped ? theme.danger : theme.success }}>
            {room.status}
          </ThemedText>
        </View>
      </View>

      <ThemedText type="small" themeColor="textSecondary" style={styles.meta}>
        {room.breakers.length} breaker{room.breakers.length === 1 ? '' : 's'} &middot; updated {room.lastUpdated}
      </ThemedText>

      <View style={styles.breakerGrid}>
        {room.breakers.map((breaker) => (
          <BreakerChip key={breaker.id} breaker={breaker} />
        ))}
      </View>
    </ThemedView>
    </Pressable>
  );
}

function BreakerChip({ breaker }: { breaker: RoomBreaker }) {
  const theme = useTheme();
  const tripped = breaker.status === 'TRIPPED';
  return (
    <View
      style={[
        styles.breakerChip,
        { backgroundColor: theme.backgroundSelected, borderColor: tripped ? theme.danger : 'transparent' },
      ]}>
      <View style={[styles.breakerDot, { backgroundColor: tripped ? theme.danger : theme.success }]} />
      <ThemedText type="small">{breaker.name}</ThemedText>
    </View>
  );
}

function BreakerCard({ breaker, selected }: { breaker: RoomBreaker; selected: boolean }) {
  const theme = useTheme();
  const tripped = breaker.status === 'TRIPPED';
  const fg = tripped ? theme.danger : theme.success;
  return (
    <View
      style={[
        modalStyles.breakerCard,
        {
          backgroundColor: tripped ? theme.dangerMuted : theme.successMuted,
          borderColor: selected ? theme.accent : 'transparent',
        },
      ]}>
      <ThemedText type="smallBold" style={{ color: fg }}>
        {breaker.name}
      </ThemedText>
      <ThemedText type="small" themeColor="textSecondary">
        {breaker.id}
      </ThemedText>
      <View style={modalStyles.breakerCardStatusRow}>
        <View style={[styles.breakerDot, { backgroundColor: fg }]} />
        <ThemedText type="small" style={{ color: fg }}>
          {tripped ? 'Tripped' : 'Normal'}
        </ThemedText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  safeArea: { flex: 1, paddingHorizontal: Spacing.four },
  header: { marginTop: Spacing.three, marginBottom: Spacing.three, gap: Spacing.two },
  summaryRow: { flexDirection: 'row', gap: Spacing.two },
  headerTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  logoutButton: {
    paddingVertical: Spacing.one,
    paddingHorizontal: Spacing.two,
  },
  title: { fontSize: 32, lineHeight: 38 },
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
  sectionHeader: {
    marginTop: Spacing.three,
    marginBottom: Spacing.two,
    letterSpacing: 0.5,
  },
  card: {
    borderRadius: Spacing.three,
    borderWidth: 1,
    padding: Spacing.three,
    marginBottom: Spacing.two,
    gap: Spacing.two,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  roomName: { fontWeight: '600' },
  statusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: Spacing.two,
    paddingVertical: 4,
    borderRadius: 999,
  },
  statusDot: { width: 6, height: 6, borderRadius: 3 },
  meta: { marginTop: -4 },
  breakerGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: Spacing.two,
    marginTop: Spacing.one,
  },
  breakerChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: Spacing.two,
    paddingVertical: 6,
    borderRadius: Spacing.two,
    borderWidth: 1,
  },
  breakerDot: { width: 6, height: 6, borderRadius: 3 },
});

const modalStyles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'flex-end',
  },
  card: {
    maxHeight: '85%',
    borderTopLeftRadius: Spacing.four,
    borderTopRightRadius: Spacing.four,
    borderWidth: 1,
    padding: Spacing.four,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: Spacing.one,
  },

  title: { fontSize: 22, marginBottom: Spacing.one },
  fieldLabel: { marginTop: Spacing.three, marginBottom: Spacing.one },
  hint: { marginBottom: Spacing.two },
  breakerGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: Spacing.two,
  },
  breakerCard: {
    borderRadius: Spacing.two,
    borderWidth: 1,
    padding: Spacing.two,
    gap: 4,
    minWidth: 110,
  },
  breakerCardStatusRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginTop: 2,
  },
  historyPanel: {
    marginTop: Spacing.three,
    borderTopWidth: 1,
    paddingTop: Spacing.three,
  },
  historyRow: {
    borderWidth: 1,
    borderRadius: Spacing.two,
    padding: Spacing.three,
    marginBottom: Spacing.two,
    gap: Spacing.one,
  },
  historyRowTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  historyNarrative: { marginTop: 2 },
  historyRowBottom: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: Spacing.one,
  },
  actionButton: {
    borderRadius: Spacing.two,
    paddingHorizontal: Spacing.three,
    paddingVertical: Spacing.two,
    alignItems: 'center',
    marginTop: Spacing.four,
    marginBottom: Spacing.three,
  },
  secondaryButton: {
    borderWidth: 1,
    backgroundColor: 'transparent',
  },
});
