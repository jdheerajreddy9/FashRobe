import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Pressable, StyleSheet, View } from 'react-native';

import { Screen } from '@/components/screen';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { ItemCard } from '@/components/wardrobe/item-card';
import { ScanCamera } from '@/components/wardrobe/scan-camera';
import { Spacing } from '@/constants/theme';
import { api } from '@/lib/api';
import { useAvatar } from '@/lib/avatar-store';
import { supabase } from '@/lib/supabase';

export default function WardrobeScreen() {
  const [scanning, setScanning] = useState(false);
  const items = useQuery({ queryKey: ['items'], queryFn: api.listItems });
  const equip = useAvatar((s) => s.equip);

  if (scanning) {
    return (
      <ScanCamera
        onDone={() => {
          setScanning(false);
          items.refetch();
        }}
      />
    );
  }

  return (
    <Screen title="Wardrobe">
      <Pressable onPress={() => setScanning(true)}>
        <ThemedView type="backgroundSelected" style={styles.scanButton}>
          <ThemedText type="smallBold">Scan clothes</ThemedText>
        </ThemedView>
      </Pressable>

      {items.isLoading && <ThemedText type="small">Loading your wardrobe…</ThemedText>}
      {items.error && (
        <ThemedText type="small" themeColor="textSecondary">
          Can't reach the API. Is it running, and is EXPO_PUBLIC_API_URL set?
        </ThemedText>
      )}
      {items.data?.length === 0 && (
        <ThemedText type="small" themeColor="textSecondary">
          No items yet. Scan your first piece of clothing.
        </ThemedText>
      )}

      <View style={styles.grid}>
        {items.data?.map((item) => (
          <ItemCard key={item.id} item={item} onPress={() => equip(item)} />
        ))}
      </View>

      {supabase && (
        <Pressable onPress={() => supabase?.auth.signOut()}>
          <ThemedText type="linkPrimary">Sign out</ThemedText>
        </Pressable>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  scanButton: { borderRadius: 999, padding: Spacing.three, alignItems: 'center' },
  grid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', rowGap: Spacing.three },
});
