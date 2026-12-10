import { CameraView, useCameraPermissions } from 'expo-camera';
import { useRef, useState } from 'react';
import { Pressable, StyleSheet, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { api, uploadPhoto } from '@/lib/api';

import { ScanReview } from './scan-review';

/**
 * Takes a photo of one or more garments, uploads it to object storage via a
 * signed URL, and asks the API to process it. Segmentation and tagging run in
 * the backend worker, then the user reviews the tags (ScanReview).
 */
export function ScanCamera({ onDone }: { onDone: () => void }) {
  const [permission, requestPermission] = useCameraPermissions();
  const camera = useRef<CameraView>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [reviewing, setReviewing] = useState<string | null>(null);

  if (reviewing) return <ScanReview scanId={reviewing} onDone={() => setReviewing(null)} />;
  if (!permission) return <View />;

  if (!permission.granted) {
    return (
      <SafeAreaView style={styles.center}>
        <ThemedText>FashRobe needs the camera to scan your clothes.</ThemedText>
        <Pressable onPress={requestPermission}>
          <ThemedText type="linkPrimary">Allow camera</ThemedText>
        </Pressable>
      </SafeAreaView>
    );
  }

  async function capture() {
    try {
      setStatus('Uploading…');
      const photo = await camera.current?.takePictureAsync({ quality: 0.8 });
      if (!photo) return;
      const scan = await api.createScan();
      if (scan.upload_url) await uploadPhoto(scan.upload_url, photo.uri);
      await api.completeScan(scan.id);
      setStatus(null);
      setReviewing(scan.id);
    } catch (e) {
      setStatus(e instanceof Error ? e.message : 'Scan failed');
    }
  }

  return (
    <View style={styles.fill}>
      <CameraView ref={camera} style={styles.fill} facing="back" />
      <SafeAreaView style={styles.overlay} edges={['bottom']}>
        <ThemedText style={styles.hint}>Lay items flat or hang them on a door, then tap Capture.</ThemedText>
        {status && <ThemedText style={styles.hint}>{status}</ThemedText>}
        <View style={styles.row}>
          <Pressable onPress={onDone}>
            <ThemedView type="backgroundElement" style={styles.button}>
              <ThemedText type="smallBold">Done</ThemedText>
            </ThemedView>
          </Pressable>
          <Pressable onPress={capture}>
            <ThemedView type="backgroundSelected" style={styles.button}>
              <ThemedText type="smallBold">Capture</ThemedText>
            </ThemedView>
          </Pressable>
        </View>
      </SafeAreaView>
    </View>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: Spacing.three, padding: Spacing.four },
  overlay: { position: 'absolute', left: 0, right: 0, bottom: 0, padding: Spacing.four, gap: Spacing.two },
  hint: { color: '#fff', textAlign: 'center' },
  row: { flexDirection: 'row', justifyContent: 'space-between' },
  button: { borderRadius: 999, paddingVertical: Spacing.three, paddingHorizontal: Spacing.five },
});
