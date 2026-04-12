export const adminPatients = [
  {
    id: 'P-1002',
    name: 'Ava Wilson',
    status: 'Review Required',
    diagnosisSummary:
      'Respiratory stress is controlled. Follow-up diagnostics indicate stable oxygen trend.',
    labCompletionStatus: 'Completed',
    workflowStage: 'Admin',
    previousDiagnoses: ['Hypertension episode', 'Mild respiratory complication'],
    pastLabReports: ['2025 CBC panel: within range', '2026 Liver panel: mild enzyme elevation'],
    medications: ['Amlodipine 5mg', 'Salbutamol inhaler'],
    insurance: {
      company: 'HealthPlus',
      type: 'Premium',
      policyId: 'HP-7742-AX',
    },
    claims: [
      { year: 2023, reason: 'Diabetes Treatment' },
      { year: 2024, reason: 'Cardiac Checkup' },
    ],
    probability: 82,
    reasons: [
      'Clinical notes are complete.',
      'Lab values align with treatment protocol.',
      'No policy conflict detected.',
    ],
  },
  {
    id: 'P-1029',
    name: 'Noah Bennett',
    status: 'Pending Fix',
    diagnosisSummary:
      'Lipid metrics improving, but discharge summary references missing one physician signature.',
    labCompletionStatus: 'Completed',
    workflowStage: 'Admin',
    previousDiagnoses: ['Hyperlipidemia management'],
    pastLabReports: ['2025 Lipid profile: elevated LDL', '2026 Creatinine: normal'],
    medications: ['Atorvastatin 10mg'],
    insurance: {
      company: 'MediSure',
      type: 'Basic',
      policyId: 'MS-1029-KL',
    },
    claims: [{ year: 2024, reason: 'Lipid Disorder Follow-up' }],
    probability: 47,
    reasons: [
      'Missing discharge summary attachment.',
      'Medication timeline has one unresolved conflict.',
    ],
  },
  {
    id: 'P-1041',
    name: 'Mia Cooper',
    status: 'Ready',
    diagnosisSummary:
      'Diabetes plan response is positive with improved glucose control across latest cycles.',
    labCompletionStatus: 'Pending Confirmation',
    workflowStage: 'Lab',
    previousDiagnoses: ['Type 2 diabetes monitoring'],
    pastLabReports: ['2025 HbA1c: 8.4', '2026 HbA1c: 7.2'],
    medications: ['Metformin 500mg'],
    insurance: {
      company: 'SecureCare',
      type: 'Premium',
      policyId: 'SC-1041-QP',
    },
    claims: [
      { year: 2022, reason: 'Routine Endocrine Assessment' },
      { year: 2025, reason: 'Diabetes Management Plan' },
    ],
    probability: 91,
    reasons: [
      'History is complete.',
      'Strong evidence score on clinical compliance.',
      'AI confidence above approval threshold.',
    ],
  },
]
