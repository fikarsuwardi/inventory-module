import { useState } from "react";
import {
  Button,
  Group,
  Modal,
  Stack,
  Text,
} from "@mantine/core";
import { Dropzone } from "@mantine/dropzone";
import { IconFileTypeCsv, IconUpload, IconX } from "@tabler/icons-react";
import { useQueryClient } from "@tanstack/react-query";
import { importCsv } from "../../api/inventory";
import type { ImportResult } from "../../types/inventory";
import { ImportResultView } from "./ImportResult";

interface Props {
  opened: boolean;
  onClose: () => void;
}

export function ImportModal({ opened, onClose }: Props) {
  const queryClient = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleClose = () => {
    setFile(null);
    setResult(null);
    setError(null);
    onClose();
  };

  const handleImport = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const res = await importCsv(file);
      setResult(res);
      // Refresh inventory table and chart after import
      queryClient.invalidateQueries({ queryKey: ["inventory-items"] });
      queryClient.invalidateQueries({ queryKey: ["stock-by-warehouse"] });
      queryClient.invalidateQueries({ queryKey: ["items-meta"] });
    } catch (e: unknown) {
      const msg =
        e instanceof Error ? e.message : "Import failed. Please try again.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      opened={opened}
      onClose={handleClose}
      title="Bulk Import Transactions"
      size="lg"
    >
      <Stack gap="md">
        {!result && (
          <>
            <Text size="sm" c="dimmed">
              Upload a CSV file with columns:{" "}
              <code>sku, warehouse, transaction_type, quantity, timestamp</code>
              <br />
              Supported types: <strong>restock</strong>, <strong>sale</strong>,{" "}
              <strong>adjustment</strong>
            </Text>

            <Dropzone
              onDrop={(files) => setFile(files[0])}
              accept={["text/csv", "application/csv", ".csv"]}
              maxFiles={1}
            >
              <Group justify="center" gap="xl" mih={80} style={{ pointerEvents: "none" }}>
                <Dropzone.Accept>
                  <IconUpload size={40} stroke={1.5} />
                </Dropzone.Accept>
                <Dropzone.Reject>
                  <IconX size={40} stroke={1.5} color="red" />
                </Dropzone.Reject>
                <Dropzone.Idle>
                  <IconFileTypeCsv size={40} stroke={1.5} />
                </Dropzone.Idle>
                <Stack gap={4}>
                  <Text size="sm" fw={500}>
                    {file ? file.name : "Drop CSV file here or click to select"}
                  </Text>
                  <Text size="xs" c="dimmed">
                    Only .csv files are accepted
                  </Text>
                </Stack>
              </Group>
            </Dropzone>

            {error && (
              <Text c="red" size="sm">
                {error}
              </Text>
            )}

            <Group justify="flex-end">
              <Button variant="subtle" onClick={handleClose}>
                Cancel
              </Button>
              <Button
                onClick={handleImport}
                loading={loading}
                disabled={!file}
                leftSection={<IconUpload size={16} />}
              >
                Import
              </Button>
            </Group>
          </>
        )}

        {result && (
          <>
            <ImportResultView result={result} />
            <Group justify="flex-end">
              <Button onClick={handleClose}>Done</Button>
            </Group>
          </>
        )}
      </Stack>
    </Modal>
  );
}
