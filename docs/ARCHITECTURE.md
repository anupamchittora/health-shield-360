# Solution architecture

```text
Synthea CSV files
        |
        v
Pandas ingestion and schema validation
        |
        +--> Member 1: patient + payer features
        +--> Member 2: claim + encounter features
        +--> Member 3: condition + observation risk features
                         |
                         v
              customer_health_360
                         |
             +-----------+------------+
             |                        |
             v                        v
       Power BI star schema     Explainable recommendation
```

## Design principles

1. Keep raw files immutable.
2. Use explicit column selection and data types.
3. Validate join cardinality before every merge.
4. Aggregate to one row per patient before integration.
5. Avoid using health data for credit or lending decisions.
6. Store no secrets or personally identifiable production data in the repository.
7. Use rule-based, explainable segmentation for the initial small dataset.
