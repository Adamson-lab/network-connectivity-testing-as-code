export interface ConnectivityAssertionInput {
  testId: string;
  maxRttMs: number;
  simulatedRttMs: number;
  expectedReachable: boolean;
  simulatedReachable: boolean;
}

export interface AssertionOutcome {
  testId: string;
  passed: boolean;
  slaHeadroomMs: number;
}

export function evaluateSlaHeadroom(assertions: ConnectivityAssertionInput[]): AssertionOutcome[] {
  return assertions.map((a) => {
    const reachOk = a.expectedReachable === a.simulatedReachable;
    const rttOk = !a.expectedReachable || a.simulatedRttMs <= a.maxRttMs;
    return {
      testId: a.testId,
      passed: reachOk && rttOk,
      slaHeadroomMs: Number((a.maxRttMs - a.simulatedRttMs).toFixed(2)),
    };
  });
}

const sample: ConnectivityAssertionInput[] = [
  {
    testId: "net-aws-eks-rds-001",
    maxRttMs: 15.0,
    simulatedRttMs: 3.4,
    expectedReachable: true,
    simulatedReachable: true,
  },
  {
    testId: "net-hyb-dc1-aws-010",
    maxRttMs: 85.0,
    simulatedRttMs: 42.5,
    expectedReachable: true,
    simulatedReachable: true,
  },
];

for (const item of evaluateSlaHeadroom(sample)) {
  console.log(`ts_assertion_runner id=${item.testId} passed=${item.passed} headroom_ms=${item.slaHeadroomMs}`);
}
