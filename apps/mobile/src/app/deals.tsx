import { useQuery } from '@tanstack/react-query';
import * as WebBrowser from 'expo-web-browser';
import { Pressable, StyleSheet } from 'react-native';

import { Screen } from '@/components/screen';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { api } from '@/lib/api';

export default function DealsScreen() {
  const deals = useQuery({ queryKey: ['deals'], queryFn: api.listDeals });

  return (
    <Screen title="Deals">
      <ThemedText type="small" themeColor="textSecondary">
        Items that fill your wardrobe gaps, from your watch list. Tapping opens the store's own page.
      </ThemedText>
      {deals.data?.length === 0 && <ThemedText type="small">No deals yet. Add a watch from Stylist.</ThemedText>}
      {deals.data?.map((d) => (
        <Pressable key={d.product_id} onPress={() => WebBrowser.openBrowserAsync(d.affiliate_url)}>
          <ThemedView type="backgroundElement" style={styles.card}>
            <ThemedText type="smallBold">{d.title}</ThemedText>
            <ThemedText type="small">
              {d.currency} {d.price.toFixed(2)} {d.below_target ? '· below your target' : ''}
            </ThemedText>
          </ThemedView>
        </Pressable>
      ))}
    </Screen>
  );
}

const styles = StyleSheet.create({
  card: { borderRadius: 16, padding: Spacing.three, gap: Spacing.one },
});
