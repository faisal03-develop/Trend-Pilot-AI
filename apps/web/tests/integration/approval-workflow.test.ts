import { describe, expect, it } from 'vitest';
import { useContentStore } from '@/stores/content.store';

describe('Content & Approval workflow store', () => {
  it('requires explicit approval to move a draft into scheduled state', () => {
    const store = useContentStore.getState();
    const pendingBefore = store.drafts.filter((d) => d.status === 'awaiting_approval');
    expect(pendingBefore.length).toBeGreaterThan(0);

    const targetId = pendingBefore[0].id;
    store.approveAndSchedule(targetId, 'Dec 12 · 09:00');

    const updated = useContentStore.getState().drafts.find((d) => d.id === targetId);
    expect(updated?.status).toBe('scheduled');
    expect(updated?.scheduledLabel).toBe('Dec 12 · 09:00');
  });
});
