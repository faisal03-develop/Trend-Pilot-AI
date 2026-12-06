export const LINKEDIN_MAX_CHARS = 3000;

export const LIFECYCLE_BADGE_MAP = {
  emerging: {
    label: 'Emerging',
    variant: 'info' as const,
  },
  growing: {
    label: 'Growing',
    variant: 'success' as const,
  },
  peaking: {
    label: 'Peaking',
    variant: 'warning' as const,
  },
  declining: {
    label: 'Declining',
    variant: 'error' as const,
  },
} as const;

export const FORMAT_LABELS = {
  text: 'Text Post',
  image: 'Image Post',
  carousel: 'Carousel',
} as const;
