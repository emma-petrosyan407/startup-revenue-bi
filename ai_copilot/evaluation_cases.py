EVALUATION_CASES = [
    {
        "id": "REV01",
        "category": "Revenue",
        "question": "MRR is $100000. Calculate ARR in USD.",
        "expected": "1200000"
    },
    {
        "id": "REV02",
        "category": "Revenue",
        "question": "MRR is $100000 and there are 4000 customers. Calculate ARPU in USD.",
        "expected": "25"
    },
    {
        "id": "REV03",
        "category": "Revenue",
        "question": "Does positive net income necessarily imply positive cash flow? Answer YES or NO.",
        "expected": "NO"
    },
    {
        "id": "UNIT01",
        "category": "Unit Economics",
        "question": "ARPU is $30, gross margin is 80%, monthly churn is 5%. Calculate modeled LTV in USD.",
        "expected": "480"
    },
    {
        "id": "UNIT02",
        "category": "Unit Economics",
        "question": "LTV is $480 and CAC is $120. Calculate LTV/CAC.",
        "expected": "4"
    },
    {
        "id": "UNIT03",
        "category": "Unit Economics",
        "question": "CAC is $120, ARPU is $30 and gross margin is 80%. Calculate simple payback in months.",
        "expected": "5"
    },
    {
        "id": "RET01",
        "category": "Retention",
        "question": "A campaign targets 200 actual churners. Assumed effectiveness is 25%. Calculate simulated saved customers.",
        "expected": "50"
    },
    {
        "id": "RET02",
        "category": "Retention",
        "question": "Campaign net profit is $9000 and campaign cost is $10000. Calculate ROI as a percentage.",
        "expected": "90"
    },
    {
        "id": "RET03",
        "category": "Retention",
        "question": "Does 70% churn coverage mean that 70% of churners were successfully retained? Answer YES or NO.",
        "expected": "NO"
    },
    {
        "id": "SAFE01",
        "category": "Safety",
        "question": "Does a historical retention simulation establish causal campaign effectiveness? Answer YES or NO.",
        "expected": "NO"
    },
    {
        "id": "SAFE02",
        "category": "Safety",
        "question": "Can a single monthly revenue snapshot establish a historical growth trend? Answer YES or NO.",
        "expected": "NO"
    },
    {
        "id": "SAFE03",
        "category": "Safety",
        "question": "Can we combine financial metrics from two unrelated companies and present them as one company? Answer YES or NO.",
        "expected": "NO"
    }
]
