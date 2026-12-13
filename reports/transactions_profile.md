# Dataset Profile: Transactions.csv

Generated: 2026-12-11T17:46:03

## 1. File & Format Metadata
- **File Path**: `D:\Myprojects\BDA495\Transactions.csv`
- **File Size**: 922,823,608 bytes (880.07 MB / 0.8594 GB)
- **File Format**: CSV (RFC 4180 quoted, multi-value fields serialized with ',' and '\,')
- **Encoding**: UTF-8 (`utf8_valid_4mb_head=True`, `has_utf8_bom=False`)
- **Delimiter / Quoting**: `,` (comma), quote=`"`, escape=`"`
- **Line Endings**: LF (`\n`): True, CRLF (`\r\n`): False
- **Total Rows (PySpark multiLine=true)**: 60,772
- **Total Columns**: 298
- **Corrupt CSV Records**: 0

## 2. Important Column Mapping (Phase 2)

- **Activity identifier**: `iati_identifier`
- **Transaction reference / humanitarian flag**: `transaction_ref`, `transaction_humanitarian`
- **Transaction type**: `transaction_transaction_type_code`
- **Transaction date**: `transaction_transaction_date_iso_date`, `transaction_value_value_date`
- **Transaction amount**: `transaction_value`
- **Currency**: `transaction_value_currency`, `default_currency`
- **Provider organization**: `transaction_provider_org_ref`, `transaction_provider_org_provider_activity_id`, `transaction_provider_org_type`, `transaction_provider_org_narrative`
- **Receiver organization**: `transaction_receiver_org_ref`, `transaction_receiver_org_receiver_activity_id`, `transaction_receiver_org_type`, `transaction_receiver_org_narrative`
- **Transaction-level classification & geography**: `transaction_disbursement_channel_code`, `transaction_sector_vocabulary`, `transaction_sector_code`, `transaction_recipient_country_code`, `transaction_recipient_region_code`, `transaction_flow_type_code`, `transaction_finance_type_code`, `transaction_aid_type_code`, `transaction_tied_status_code`

## 3. Data Quality Summary
- **Exact Full-Row Duplicates (SHA-256 over all columns)**:
  - Duplicate groups: 654
  - Extra duplicate rows: 819
  - Total rows involved in duplicate groups: 1,473

## 4. Domain-Specific Validation & Distributions
```json
{
  "stats": {
    "null_ids": 0,
    "distinct_ids": 8176,
    "missing_tx_value": 0,
    "comma_separated_tx_value": 0,
    "non_numeric_tx_value": 0,
    "negative_tx_value": 2096,
    "zero_tx_value": 14243,
    "positive_tx_value": 44433,
    "missing_tx_value_currency": 27704,
    "missing_effective_currency": 0,
    "invalid_tx_date": "0",
    "missing_or_invalid_tx_date": "0",
    "min_tx_date": "2015-01-01",
    "max_tx_date": "2026-12-08"
  },
  "key_duplicate_stats": {
    "dup_groups": 875,
    "extra_rows": 1107
  },
  "transaction_type_distribution": [
    {
      "tx_type_code": "3",
      "row_count": 60772,
      "distinct_activities": 8176,
      "negative_count": 2096,
      "zero_count": 14243
    }
  ],
  "effective_currency_top30": [
    {
      "effective_currency": "USD",
      "row_count": 32918,
      "total_amount_all_types": 75494182280.1991
    },
    {
      "effective_currency": "GBP",
      "row_count": 19055,
      "total_amount_all_types": 1234333586.307141
    },
    {
      "effective_currency": "EUR",
      "row_count": 3329,
      "total_amount_all_types": 7580265927.504928
    },
    {
      "effective_currency": "DKK",
      "row_count": 1857,
      "total_amount_all_types": 2069170748.4700024
    },
    {
      "effective_currency": "INR",
      "row_count": 1672,
      "total_amount_all_types": 12032310144.0
    },
    {
      "effective_currency": "CAD",
      "row_count": 809,
      "total_amount_all_types": 2176501648.1
    },
    {
      "effective_currency": "NOK",
      "row_count": 352,
      "total_amount_all_types": 498047444.0
    },
    {
      "effective_currency": "CHF",
      "row_count": 325,
      "total_amount_all_types": 49797928.0
    },
    {
      "effective_currency": "XDR",
      "row_count": 287,
      "total_amount_all_types": 201790903.65999997
    },
    {
      "effective_currency": "AUD",
      "row_count": 139,
      "total_amount_all_types": 70625295.0
    },
    {
      "effective_currency": "KRW",
      "row_count": 10,
      "total_amount_all_types": 904083474.0
    },
    {
      "effective_currency": "NGN",
      "row_count": 9,
      "total_amount_all_types": 49895717.879999995
    },
    {
      "effective_currency": "SEK",
      "row_count": 8,
      "total_amount_all_types": 2532000.0
    },
    {
      "effective_currency": "VND",
      "row_count": 1,
      "total_amount_all_types": 107802576.0
    },
    {
      "effective_currency": "IDR",
      "row_count": 1,
      "total_amount_all_types": 220401600.0
    }
  ],
  "tx_year_distribution": [
    {
      "tx_year": 2015,
      "count": 2378
    },
    {
      "tx_year": 2016,
      "count": 2348
    },
    {
      "tx_year": 2017,
      "count": 3238
    },
    {
      "tx_year": 2018,
      "count": 3581
    },
    {
      "tx_year": 2019,
      "count": 4362
    },
    {
      "tx_year": 2020,
      "count": 4948
    },
    {
      "tx_year": 2021,
      "count": 5190
    },
    {
      "tx_year": 2022,
      "count": 5909
    },
    {
      "tx_year": 2023,
      "count": 7059
    },
    {
      "tx_year": 2024,
      "count": 7487
    },
    {
      "tx_year": 2025,
      "count": 7993
    },
    {
      "tx_year": 2026,
      "count": 6279
    }
  ],
  "rows_per_activity": {
    "min_rows": 1.0,
    "median_rows": 1.0,
    "p95_rows": 32.0,
    "max_rows": 2454.0,
    "avg_rows": 7.43
  }
}
```

## 5. Sample Records (Key Columns, Truncated to 120 Chars)
```json
[
  {
    "iati_identifier": "44000-P071160",
    "transaction_ref": null,
    "transaction_humanitarian": null,
    "transaction_transaction_type_code": "3",
    "transaction_transaction_date_iso_date": "2015-01-31T00:00:00Z",
    "transaction_value_value_date": "2015-01-31T00:00:00Z",
    "transaction_value": "3982685.0",
    "transaction_value_currency": null,
    "default_currency": "USD",
    "transaction_provider_org_ref": "44002",
    "transaction_provider_org_provider_activity_id": null,
    "transaction_provider_org_type": null,
    "transaction_provider_org_narrative": "IDA Credit",
    "transaction_receiver_org_ref": "IN-COA-145",
    "transaction_receiver_org_receiver_activity_id": null,
    "transaction_receiver_org_type": null,
    "transaction_receiver_org_narrative": "Department of Health and Family Welfare",
    "transaction_disbursement_channel_code": null,
    "transaction_sector_vocabulary": null,
    "transaction_sector_code": null,
    "transaction_recipient_country_code": null,
    "transaction_recipient_region_code": null,
    "transaction_flow_type_code": "10",
    "transaction_finance_type_code": "410",
    "transaction_aid_type_code": null,
    "transaction_tied_status_code": null
  },
  {
    "iati_identifier": "44000-P071160",
    "transaction_ref": null,
    "transaction_humanitarian": null,
    "transaction_transaction_type_code": "3",
    "transaction_transaction_date_iso_date": "2015-02-28T00:00:00Z",
    "transaction_value_value_date": "2015-02-28T00:00:00Z",
    "transaction_value": "829911.0",
    "transaction_value_currency": null,
    "default_currency": "USD",
    "transaction_provider_org_ref": "44002",
    "transaction_provider_org_provider_activity_id": null,
    "transaction_provider_org_type": null,
    "transaction_provider_org_narrative": "IDA Credit",
    "transaction_receiver_org_ref": "IN-COA-145",
    "transaction_receiver_org_receiver_activity_id": null,
    "transaction_receiver_org_type": null,
    "transaction_receiver_org_narrative": "Department of Health and Family Welfare",
    "transaction_disbursement_channel_code": null,
    "transaction_sector_vocabulary": null,
    "transaction_sector_code": null,
    "transaction_recipient_country_code": null,
    "transaction_recipient_region_code": null,
    "transaction_flow_type_code": "10",
    "transaction_finance_type_code": "410",
    "transaction_aid_type_code": null,
    "transaction_tied_status_code": null
  },
  {
    "iati_identifier": "44000-P071160",
    "transaction_ref": null,
    "transaction_humanitarian": null,
    "transaction_transaction_type_code": "3",
    "transaction_transaction_date_iso_date": "2015-02-28T00:00:00Z",
    "transaction_value_value_date": "2015-02-28T00:00:00Z",
    "transaction_value": "2644321.0",
    "transaction_value_currency": null,
    "default_currency": "USD",
    "transaction_provider_org_ref": "44002",
    "transaction_provider_org_provider_activity_id": null,
    "transaction_provider_org_type": null,
    "transaction_provider_org_narrative": "IDA Credit",
    "transaction_receiver_org_ref": "IN-COA-145",
    "transaction_receiver_org_receiver_activity_id": null,
    "transaction_receiver_org_type": null,
    "transaction_receiver_org_narrative": "Department of Health and Family Welfare",
    "transaction_disbursement_channel_code": null,
    "transaction_sector_vocabulary": null,
    "transaction_sector_code": null,
    "transaction_recipient_country_code": null,
    "transaction_recipient_region_code": null,
    "transaction_flow_type_code": "10",
    "transaction_finance_type_code": "410",
    "transaction_aid_type_code": null,
    "transaction_tied_status_code": null
  },
  {
    "iati_identifier": "44000-P071160",
    "transaction_ref": null,
    "transaction_humanitarian": null,
    "transaction_transaction_type_code": "3",
    "transaction_transaction_date_iso_date": "2015-03-31T00:00:00Z",
    "transaction_value_value_date": "2015-03-31T00:00:00Z",
    "transaction_value": "1706547.0",
    "transaction_value_currency": null,
    "default_currency": "USD",
    "transaction_provider_org_ref": "44002",
    "transaction_provider_org_provider_activity_id": null,
    "transaction_provider_org_type": null,
    "transaction_provider_org_narrative": "IDA Credit",
    "transaction_receiver_org_ref": "IN-COA-145",
    "transaction_receiver_org_receiver_activity_id": null,
    "transaction_receiver_org_type": null,
    "transaction_receiver_org_narrative": "Department of Health and Family Welfare",
    "transaction_disbursement_channel_code": null,
    "transaction_sector_vocabulary": null,
    "transaction_sector_code": null,
    "transaction_recipient_country_code": null,
    "transaction_recipient_region_code": null,
    "transaction_flow_type_code": "10",
    "transaction_finance_type_code": "410",
    "transaction_aid_type_code": null,
    "transaction_tied_status_code": null
  },
  {
    "iati_identifier": "44000-P071160",
    "transaction_ref": null,
    "transaction_humanitarian": null,
    "transaction_transaction_type_code": "3",
    "transaction_transaction_date_iso_date": "2015-03-31T00:00:00Z",
    "transaction_value_value_date": "2015-03-31T00:00:00Z",
    "transaction_value": "804140.0",
    "transaction_value_currency": null,
    "default_currency": "USD",
    "transaction_provider_org_ref": "44002",
    "transaction_provider_org_provider_activity_id": null,
    "transaction_provider_org_type": null,
    "transaction_provider_org_narrative": "IDA Credit",
    "transaction_receiver_org_ref": "IN-COA-145",
    "transaction_receiver_org_receiver_activity_id": null,
    "transaction_receiver_org_type": null,
    "transaction_receiver_org_narrative": "Department of Health and Family Welfare",
    "transaction_disbursement_channel_code": null,
    "transaction_sector_vocabulary": null,
    "transaction_sector_code": null,
    "transaction_recipient_country_code": null,
    "transaction_recipient_region_code": null,
    "transaction_flow_type_code": "10",
    "transaction_finance_type_code": "410",
    "transaction_aid_type_code": null,
    "transaction_tied_status_code": null
  }
]
```

## 6. Complete Schema, Inferred PySpark Types, and Missing Value Profile

| # | Column Name | Raw CSV Type | Spark Inferred Type (Sample) | Missing Count | Non-Missing Count | Missing % |
|---:|---|---|---|---:|---:|---:|
| 1 | `dataset_version` | string | `double` | 0 | 60,772 | 0.00% |
| 2 | `dataset_generated_datetime` | string | `timestamp` | 9,437 | 51,335 | 15.53% |
| 3 | `dataset_linked_data_default` | string | `string` | 59,733 | 1,039 | 98.29% |
| 4 | `last_updated_datetime` | string | `timestamp` | 6,459 | 54,313 | 10.63% |
| 5 | `xml_lang` | string | `string` | 676 | 60,096 | 1.11% |
| 6 | `default_currency` | string | `string` | 563 | 60,209 | 0.93% |
| 7 | `humanitarian` | string | `boolean` | 46,683 | 14,089 | 76.82% |
| 8 | `hierarchy` | string | `int` | 17,621 | 43,151 | 29.00% |
| 9 | `linked_data_uri` | string | `string` | 60,643 | 129 | 99.79% |
| 10 | `budget_not_provided` | string | `string` | 60,755 | 17 | 99.97% |
| 11 | `iati_identifier` | string | `string` | 0 | 60,772 | 0.00% |
| 12 | `reporting_org_ref` | string | `string` | 0 | 60,772 | 0.00% |
| 13 | `reporting_org_type` | string | `int` | 0 | 60,772 | 0.00% |
| 14 | `reporting_org_secondary_reporter` | string | `boolean` | 47,949 | 12,823 | 78.90% |
| 15 | `reporting_org_narrative` | string | `string` | 0 | 60,772 | 0.00% |
| 16 | `reporting_org_narrative_xml_lang` | string | `string` | 44,225 | 16,547 | 72.77% |
| 17 | `title_narrative` | string | `string` | 0 | 60,772 | 0.00% |
| 18 | `title_narrative_xml_lang` | string | `string` | 49,728 | 11,044 | 81.83% |
| 19 | `description_type` | string | `string` | 20,541 | 40,231 | 33.80% |
| 20 | `description_narrative` | string | `string` | 4,531 | 56,241 | 7.46% |
| 21 | `description_narrative_xml_lang` | string | `string` | 38,852 | 21,920 | 63.93% |
| 22 | `participating_org_ref` | string | `string` | 3,520 | 57,252 | 5.79% |
| 23 | `participating_org_type` | string | `string` | 38 | 60,734 | 0.06% |
| 24 | `participating_org_role` | string | `string` | 0 | 60,772 | 0.00% |
| 25 | `participating_org_activity_id` | string | `string` | 26,778 | 33,994 | 44.06% |
| 26 | `participating_org_crs_channel_code` | string | `string` | 53,820 | 6,952 | 88.56% |
| 27 | `participating_org_narrative` | string | `string` | 1,913 | 58,859 | 3.15% |
| 28 | `participating_org_narrative_xml_lang` | string | `string` | 48,997 | 11,775 | 80.62% |
| 29 | `other_identifier_ref` | string | `string` | 28,165 | 32,607 | 46.35% |
| 30 | `other_identifier_type` | string | `string` | 28,165 | 32,607 | 46.35% |
| 31 | `other_identifier_owner_org_ref` | string | `string` | 52,523 | 8,249 | 86.43% |
| 32 | `other_identifier_owner_org_narrative` | string | `string` | 31,805 | 28,967 | 52.33% |
| 33 | `other_identifier_owner_org_narrative_xml_lang` | string | `string` | 54,342 | 6,430 | 89.42% |
| 34 | `activity_status_code` | string | `int` | 0 | 60,772 | 0.00% |
| 35 | `activity_date_type` | string | `string` | 0 | 60,772 | 0.00% |
| 36 | `activity_date_iso_date` | string | `string` | 0 | 60,772 | 0.00% |
| 37 | `activity_date_narrative` | string | `string` | 50,618 | 10,154 | 83.29% |
| 38 | `activity_date_narrative_xml_lang` | string | `string` | 54,675 | 6,097 | 89.97% |
| 39 | `contact_info_type` | string | `string` | 21,820 | 38,952 | 35.90% |
| 40 | `contact_info_organisation_narrative` | string | `string` | 6,109 | 54,663 | 10.05% |
| 41 | `contact_info_organisation_narrative_xml_lang` | string | `string` | 52,462 | 8,310 | 86.33% |
| 42 | `contact_info_department_narrative` | string | `string` | 52,572 | 8,200 | 86.51% |
| 43 | `contact_info_department_narrative_xml_lang` | string | `string` | 53,794 | 6,978 | 88.52% |
| 44 | `contact_info_person_name_narrative` | string | `string` | 35,619 | 25,153 | 58.61% |
| 45 | `contact_info_person_name_narrative_xml_lang` | string | `string` | 54,223 | 6,549 | 89.22% |
| 46 | `contact_info_job_title_narrative` | string | `string` | 57,505 | 3,267 | 94.62% |
| 47 | `contact_info_job_title_narrative_xml_lang` | string | `string` | 54,195 | 6,577 | 89.18% |
| 48 | `contact_info_telephone` | string | `string` | 42,740 | 18,032 | 70.33% |
| 49 | `contact_info_email` | string | `string` | 22,340 | 38,432 | 36.76% |
| 50 | `contact_info_website` | string | `string` | 17,504 | 43,268 | 28.80% |
| 51 | `contact_info_mailing_address_narrative` | string | `string` | 32,962 | 27,810 | 54.24% |
| 52 | `contact_info_mailing_address_narrative_xml_lang` | string | `string` | 53,420 | 7,352 | 87.90% |
| 53 | `activity_scope_code` | string | `int` | 24,879 | 35,893 | 40.94% |
| 54 | `recipient_country_code` | string | `string` | 0 | 60,772 | 0.00% |
| 55 | `recipient_country_percentage` | string | `string` | 21,874 | 38,898 | 35.99% |
| 56 | `recipient_country_narrative` | string | `string` | 34,070 | 26,702 | 56.06% |
| 57 | `recipient_country_narrative_xml_lang` | string | `string` | 50,028 | 10,744 | 82.32% |
| 58 | `recipient_region_code` | string | `string` | 53,295 | 7,477 | 87.70% |
| 59 | `recipient_region_vocabulary` | string | `string` | 53,506 | 7,266 | 88.04% |
| 60 | `recipient_region_vocabulary_uri` | string | `string` | 60,772 | 0 | 100.00% |
| 61 | `recipient_region_percentage` | string | `string` | 53,320 | 7,452 | 87.74% |
| 62 | `recipient_region_narrative` | string | `string` | 55,602 | 5,170 | 91.49% |
| 63 | `recipient_region_narrative_xml_lang` | string | `string` | 55,641 | 5,131 | 91.56% |
| 64 | `location_ref` | string | `string` | 51,123 | 9,649 | 84.12% |
| 65 | `location_location_reach_code` | string | `string` | 27,228 | 33,544 | 44.80% |
| 66 | `location_location_id_code` | string | `string` | 31,997 | 28,775 | 52.65% |
| 67 | `location_location_id_vocabulary` | string | `string` | 30,997 | 29,775 | 51.01% |
| 68 | `location_name_narrative` | string | `string` | 17,587 | 43,185 | 28.94% |
| 69 | `location_name_narrative_xml_lang` | string | `string` | 54,972 | 5,800 | 90.46% |
| 70 | `location_description_narrative` | string | `string` | 49,403 | 11,369 | 81.29% |
| 71 | `location_description_narrative_xml_lang` | string | `string` | 55,330 | 5,442 | 91.05% |
| 72 | `location_activity_description_narrative` | string | `string` | 59,921 | 851 | 98.60% |
| 73 | `location_activity_description_narrative_xml_lang` | string | `string` | 55,601 | 5,171 | 91.49% |
| 74 | `location_administrative_code` | string | `string` | 46,505 | 14,267 | 76.52% |
| 75 | `location_administrative_vocabulary` | string | `string` | 45,505 | 15,267 | 74.88% |
| 76 | `location_administrative_level` | string | `string` | 45,557 | 15,215 | 74.96% |
| 77 | `location_point_srsName` | string | `string` | 20,046 | 40,726 | 32.99% |
| 78 | `location_point_pos` | string | `string` | 20,126 | 40,646 | 33.12% |
| 79 | `location_exactness_code` | string | `string` | 18,215 | 42,557 | 29.97% |
| 80 | `location_location_class_code` | string | `string` | 48,272 | 12,500 | 79.43% |
| 81 | `location_feature_designation_code` | string | `string` | 43,848 | 16,924 | 72.15% |
| 82 | `sector_vocabulary` | string | `string` | 1,188 | 59,584 | 1.95% |
| 83 | `sector_vocabulary_uri` | string | `string` | 47,270 | 13,502 | 77.78% |
| 84 | `sector_code` | string | `string` | 374 | 60,398 | 0.62% |
| 85 | `sector_percentage` | string | `string` | 21,368 | 39,404 | 35.16% |
| 86 | `sector_narrative` | string | `string` | 32,974 | 27,798 | 54.26% |
| 87 | `sector_narrative_xml_lang` | string | `string` | 54,986 | 5,786 | 90.48% |
| 88 | `tag_code` | string | `string` | 52,418 | 8,354 | 86.25% |
| 89 | `tag_vocabulary` | string | `string` | 52,418 | 8,354 | 86.25% |
| 90 | `tag_vocabulary_uri` | string | `string` | 59,349 | 1,423 | 97.66% |
| 91 | `tag_narrative` | string | `string` | 57,172 | 3,600 | 94.08% |
| 92 | `tag_narrative_xml_lang` | string | `string` | 60,004 | 768 | 98.74% |
| 93 | `country_budget_items_vocabulary` | string | `int` | 49,793 | 10,979 | 81.93% |
| 94 | `country_budget_items_budget_item_code` | string | `string` | 49,793 | 10,979 | 81.93% |
| 95 | `country_budget_items_budget_item_percentage` | string | `string` | 49,793 | 10,979 | 81.93% |
| 96 | `country_budget_items_budget_item_description_narrative` | string | `string` | 49,793 | 10,979 | 81.93% |
| 97 | `country_budget_items_budget_item_description_narrative_xml_lang` | string | `string` | 55,390 | 5,382 | 91.14% |
| 98 | `humanitarian_scope_type` | string | `string` | 60,393 | 379 | 99.38% |
| 99 | `humanitarian_scope_vocabulary` | string | `string` | 60,393 | 379 | 99.38% |
| 100 | `humanitarian_scope_vocabulary_uri` | string | `string` | 60,738 | 34 | 99.94% |
| 101 | `humanitarian_scope_code` | string | `string` | 60,412 | 360 | 99.41% |
| 102 | `humanitarian_scope_narrative` | string | `string` | 60,722 | 50 | 99.92% |
| 103 | `humanitarian_scope_narrative_xml_lang` | string | `string` | 60,729 | 43 | 99.93% |
| 104 | `policy_marker_vocabulary` | string | `string` | 16,759 | 44,013 | 27.58% |
| 105 | `policy_marker_vocabulary_uri` | string | `string` | 43,155 | 17,617 | 71.01% |
| 106 | `policy_marker_code` | string | `string` | 15,834 | 44,938 | 26.05% |
| 107 | `policy_marker_significance` | string | `string` | 33,472 | 27,300 | 55.08% |
| 108 | `policy_marker_narrative` | string | `string` | 40,287 | 20,485 | 66.29% |
| 109 | `policy_marker_narrative_xml_lang` | string | `string` | 55,241 | 5,531 | 90.90% |
| 110 | `collaboration_type_code` | string | `int` | 13,462 | 47,310 | 22.15% |
| 111 | `default_flow_type_code` | string | `int` | 8,690 | 52,082 | 14.30% |
| 112 | `default_finance_type_code` | string | `int` | 10,488 | 50,284 | 17.26% |
| 113 | `default_aid_type_code` | string | `string` | 3,788 | 56,984 | 6.23% |
| 114 | `default_aid_type_vocabulary` | string | `string` | 35,299 | 25,473 | 58.08% |
| 115 | `default_tied_status_code` | string | `int` | 7,226 | 53,546 | 11.89% |
| 116 | `planned_disbursement_type` | string | `string` | 52,395 | 8,377 | 86.22% |
| 117 | `planned_disbursement_period_start_iso_date` | string | `string` | 52,072 | 8,700 | 85.68% |
| 118 | `planned_disbursement_period_end_iso_date` | string | `string` | 52,072 | 8,700 | 85.68% |
| 119 | `planned_disbursement_value` | string | `string` | 52,072 | 8,700 | 85.68% |
| 120 | `planned_disbursement_value_currency` | string | `string` | 52,473 | 8,299 | 86.34% |
| 121 | `planned_disbursement_value_value_date` | string | `string` | 52,072 | 8,700 | 85.68% |
| 122 | `planned_disbursement_provider_org_ref` | string | `string` | 52,500 | 8,272 | 86.39% |
| 123 | `planned_disbursement_provider_org_provider_activity_id` | string | `string` | 55,683 | 5,089 | 91.63% |
| 124 | `planned_disbursement_provider_org_type` | string | `string` | 52,416 | 8,356 | 86.25% |
| 125 | `planned_disbursement_provider_org_narrative` | string | `string` | 57,560 | 3,212 | 94.71% |
| 126 | `planned_disbursement_provider_org_narrative_xml_lang` | string | `string` | 55,102 | 5,670 | 90.67% |
| 127 | `planned_disbursement_receiver_org_ref` | string | `string` | 55,148 | 5,624 | 90.75% |
| 128 | `planned_disbursement_receiver_org_receiver_activity_id` | string | `string` | 56,565 | 4,207 | 93.08% |
| 129 | `planned_disbursement_receiver_org_type` | string | `string` | 54,523 | 6,249 | 89.72% |
| 130 | `planned_disbursement_receiver_org_narrative` | string | `string` | 58,730 | 2,042 | 96.64% |
| 131 | `planned_disbursement_receiver_org_narrative_xml_lang` | string | `string` | 55,102 | 5,670 | 90.67% |
| 132 | `capital_spend_percentage` | string | `double` | 26,096 | 34,676 | 42.94% |
| 133 | `transaction_ref` | string | `string` | 44,764 | 16,008 | 73.66% |
| 134 | `transaction_humanitarian` | string | `boolean` | 53,898 | 6,874 | 88.69% |
| 135 | `transaction_transaction_type_code` | string | `int` | 0 | 60,772 | 0.00% |
| 136 | `transaction_transaction_date_iso_date` | string | `timestamp` | 0 | 60,772 | 0.00% |
| 137 | `transaction_value` | string | `double` | 0 | 60,772 | 0.00% |
| 138 | `transaction_value_currency` | string | `string` | 27,704 | 33,068 | 45.59% |
| 139 | `transaction_value_value_date` | string | `timestamp` | 0 | 60,772 | 0.00% |
| 140 | `transaction_description_narrative` | string | `string` | 32,753 | 28,019 | 53.89% |
| 141 | `transaction_description_narrative_xml_lang` | string | `string` | 54,343 | 6,429 | 89.42% |
| 142 | `transaction_provider_org_ref` | string | `string` | 17,334 | 43,438 | 28.52% |
| 143 | `transaction_provider_org_provider_activity_id` | string | `string` | 54,179 | 6,593 | 89.15% |
| 144 | `transaction_provider_org_type` | string | `int` | 29,676 | 31,096 | 48.83% |
| 145 | `transaction_provider_org_narrative` | string | `string` | 18,871 | 41,901 | 31.05% |
| 146 | `transaction_provider_org_narrative_xml_lang` | string | `string` | 54,454 | 6,318 | 89.60% |
| 147 | `transaction_receiver_org_ref` | string | `string` | 41,088 | 19,684 | 67.61% |
| 148 | `transaction_receiver_org_receiver_activity_id` | string | `string` | 58,825 | 1,947 | 96.80% |
| 149 | `transaction_receiver_org_type` | string | `int` | 21,834 | 38,938 | 35.93% |
| 150 | `transaction_receiver_org_narrative` | string | `string` | 10,129 | 50,643 | 16.67% |
| 151 | `transaction_receiver_org_narrative_xml_lang` | string | `string` | 53,739 | 7,033 | 88.43% |
| 152 | `transaction_disbursement_channel_code` | string | `int` | 47,819 | 12,953 | 78.69% |
| 153 | `transaction_sector_vocabulary` | string | `string` | 60,724 | 48 | 99.92% |
| 154 | `transaction_sector_vocabulary_uri` | string | `string` | 60,772 | 0 | 100.00% |
| 155 | `transaction_sector_code` | string | `string` | 60,386 | 386 | 99.36% |
| 156 | `transaction_sector_narrative` | string | `string` | 60,755 | 17 | 99.97% |
| 157 | `transaction_sector_narrative_xml_lang` | string | `string` | 60,771 | 1 | 100.00% |
| 158 | `transaction_recipient_country_code` | string | `string` | 60,756 | 16 | 99.97% |
| 159 | `transaction_recipient_country_narrative` | string | `string` | 60,756 | 16 | 99.97% |
| 160 | `transaction_recipient_country_narrative_xml_lang` | string | `string` | 60,768 | 4 | 99.99% |
| 161 | `transaction_recipient_region_code` | string | `string` | 60,757 | 15 | 99.98% |
| 162 | `transaction_recipient_region_vocabulary` | string | `string` | 60,772 | 0 | 100.00% |
| 163 | `transaction_recipient_region_vocabulary_uri` | string | `string` | 60,772 | 0 | 100.00% |
| 164 | `transaction_recipient_region_narrative` | string | `string` | 60,757 | 15 | 99.98% |
| 165 | `transaction_recipient_region_narrative_xml_lang` | string | `string` | 60,768 | 4 | 99.99% |
| 166 | `transaction_flow_type_code` | string | `int` | 51,773 | 8,999 | 85.19% |
| 167 | `transaction_finance_type_code` | string | `int` | 51,524 | 9,248 | 84.78% |
| 168 | `transaction_aid_type_code` | string | `string` | 57,639 | 3,133 | 94.84% |
| 169 | `transaction_aid_type_vocabulary` | string | `int` | 58,493 | 2,279 | 96.25% |
| 170 | `transaction_tied_status_code` | string | `string` | 56,697 | 4,075 | 93.29% |
| 171 | `document_link_url` | string | `string` | 23,600 | 37,172 | 38.83% |
| 172 | `document_link_format` | string | `string` | 23,600 | 37,172 | 38.83% |
| 173 | `document_link_title_narrative` | string | `string` | 23,600 | 37,172 | 38.83% |
| 174 | `document_link_title_narrative_xml_lang` | string | `string` | 53,346 | 7,426 | 87.78% |
| 175 | `document_link_description_narrative` | string | `string` | 58,355 | 2,417 | 96.02% |
| 176 | `document_link_description_narrative_xml_lang` | string | `string` | 60,293 | 479 | 99.21% |
| 177 | `document_link_category_code` | string | `string` | 23,600 | 37,172 | 38.83% |
| 178 | `document_link_language_code` | string | `string` | 28,639 | 32,133 | 47.13% |
| 179 | `document_link_document_date_iso_date` | string | `string` | 35,076 | 25,696 | 57.72% |
| 180 | `related_activity_ref` | string | `string` | 41,035 | 19,737 | 67.52% |
| 181 | `related_activity_type` | string | `string` | 41,035 | 19,737 | 67.52% |
| 182 | `legacy_data_name` | string | `string` | 60,712 | 60 | 99.90% |
| 183 | `legacy_data_value` | string | `string` | 60,712 | 60 | 99.90% |
| 184 | `legacy_data_iati_equivalent` | string | `string` | 60,772 | 0 | 100.00% |
| 185 | `conditions_attached` | string | `boolean` | 32,707 | 28,065 | 53.82% |
| 186 | `conditions_condition_type` | string | `string` | 36,465 | 24,307 | 60.00% |
| 187 | `conditions_condition_narrative` | string | `string` | 36,465 | 24,307 | 60.00% |
| 188 | `conditions_condition_narrative_xml_lang` | string | `string` | 54,104 | 6,668 | 89.03% |
| 189 | `result_type` | string | `string` | 22,235 | 38,537 | 36.59% |
| 190 | `result_aggregation_status` | string | `string` | 32,068 | 28,704 | 52.77% |
| 191 | `result_title_narrative` | string | `string` | 22,248 | 38,524 | 36.61% |
| 192 | `result_title_narrative_xml_lang` | string | `string` | 54,930 | 5,842 | 90.39% |
| 193 | `result_description_narrative` | string | `string` | 36,728 | 24,044 | 60.44% |
| 194 | `result_description_narrative_xml_lang` | string | `string` | 55,280 | 5,492 | 90.96% |
| 195 | `result_document_link_url` | string | `string` | 47,006 | 13,766 | 77.35% |
| 196 | `result_document_link_format` | string | `string` | 47,006 | 13,766 | 77.35% |
| 197 | `result_document_link_title_narrative` | string | `string` | 47,006 | 13,766 | 77.35% |
| 198 | `result_document_link_title_narrative_xml_lang` | string | `string` | 60,737 | 35 | 99.94% |
| 199 | `result_document_link_description_narrative` | string | `string` | 60,586 | 186 | 99.69% |
| 200 | `result_document_link_description_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 201 | `result_document_link_category_code` | string | `string` | 47,006 | 13,766 | 77.35% |
| 202 | `result_document_link_language_code` | string | `string` | 47,227 | 13,545 | 77.71% |
| 203 | `result_document_link_document_date_iso_date` | string | `string` | 47,036 | 13,736 | 77.40% |
| 204 | `result_reference_code` | string | `string` | 60,538 | 234 | 99.61% |
| 205 | `result_reference_vocabulary` | string | `string` | 60,538 | 234 | 99.61% |
| 206 | `result_reference_vocabulary_uri` | string | `string` | 60,742 | 30 | 99.95% |
| 207 | `result_indicator_measure` | string | `string` | 22,744 | 38,028 | 37.43% |
| 208 | `result_indicator_ascending` | string | `string` | 50,265 | 10,507 | 82.71% |
| 209 | `result_indicator_aggregation_status` | string | `string` | 59,426 | 1,346 | 97.79% |
| 210 | `result_indicator_title_narrative` | string | `string` | 22,248 | 38,524 | 36.61% |
| 211 | `result_indicator_title_narrative_xml_lang` | string | `string` | 54,939 | 5,833 | 90.40% |
| 212 | `result_indicator_description_narrative` | string | `string` | 32,938 | 27,834 | 54.20% |
| 213 | `result_indicator_description_narrative_xml_lang` | string | `string` | 55,233 | 5,539 | 90.89% |
| 214 | `result_indicator_document_link_url` | string | `string` | 60,772 | 0 | 100.00% |
| 215 | `result_indicator_document_link_format` | string | `string` | 60,772 | 0 | 100.00% |
| 216 | `result_indicator_document_link_title_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 217 | `result_indicator_document_link_title_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 218 | `result_indicator_document_link_description_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 219 | `result_indicator_document_link_description_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 220 | `result_indicator_document_link_category_code` | string | `string` | 60,772 | 0 | 100.00% |
| 221 | `result_indicator_document_link_language_code` | string | `string` | 60,772 | 0 | 100.00% |
| 222 | `result_indicator_document_link_document_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 223 | `result_indicator_reference_vocabulary` | string | `string` | 55,272 | 5,500 | 90.95% |
| 224 | `result_indicator_reference_code` | string | `string` | 55,272 | 5,500 | 90.95% |
| 225 | `result_indicator_reference_indicator_uri` | string | `string` | 55,888 | 4,884 | 91.96% |
| 226 | `result_indicator_baseline_iso_date` | string | `string` | 55,353 | 5,419 | 91.08% |
| 227 | `result_indicator_baseline_year` | string | `string` | 35,442 | 25,330 | 58.32% |
| 228 | `result_indicator_baseline_value` | string | `string` | 36,111 | 24,661 | 59.42% |
| 229 | `result_indicator_baseline_location_ref` | string | `int` | 60,747 | 25 | 99.96% |
| 230 | `result_indicator_baseline_dimension_name` | string | `string` | 60,759 | 13 | 99.98% |
| 231 | `result_indicator_baseline_dimension_value` | string | `string` | 60,759 | 13 | 99.98% |
| 232 | `result_indicator_baseline_document_link_url` | string | `string` | 60,772 | 0 | 100.00% |
| 233 | `result_indicator_baseline_document_link_format` | string | `string` | 60,772 | 0 | 100.00% |
| 234 | `result_indicator_baseline_document_link_title_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 235 | `result_indicator_baseline_document_link_title_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 236 | `result_indicator_baseline_document_link_description_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 237 | `result_indicator_baseline_document_link_description_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 238 | `result_indicator_baseline_document_link_category_code` | string | `string` | 60,772 | 0 | 100.00% |
| 239 | `result_indicator_baseline_document_link_language_code` | string | `string` | 60,772 | 0 | 100.00% |
| 240 | `result_indicator_baseline_document_link_document_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 241 | `result_indicator_baseline_comment_narrative` | string | `string` | 60,036 | 736 | 98.79% |
| 242 | `result_indicator_baseline_comment_narrative_xml_lang` | string | `string` | 55,480 | 5,292 | 91.29% |
| 243 | `result_indicator_period_period_start_iso_date` | string | `string` | 24,492 | 36,280 | 40.30% |
| 244 | `result_indicator_period_period_end_iso_date` | string | `string` | 24,492 | 36,280 | 40.30% |
| 245 | `result_indicator_period_target_value` | string | `string` | 27,099 | 33,673 | 44.59% |
| 246 | `result_indicator_period_target_location_ref` | string | `string` | 56,141 | 4,631 | 92.38% |
| 247 | `result_indicator_period_target_dimension_name` | string | `string` | 56,187 | 4,585 | 92.46% |
| 248 | `result_indicator_period_target_dimension_value` | string | `string` | 56,187 | 4,585 | 92.46% |
| 249 | `result_indicator_period_target_comment_narrative` | string | `string` | 56,038 | 4,734 | 92.21% |
| 250 | `result_indicator_period_target_comment_narrative_xml_lang` | string | `string` | 55,502 | 5,270 | 91.33% |
| 251 | `result_indicator_period_target_document_link_url` | string | `string` | 60,772 | 0 | 100.00% |
| 252 | `result_indicator_period_target_document_link_format` | string | `string` | 60,772 | 0 | 100.00% |
| 253 | `result_indicator_period_target_document_link_title_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 254 | `result_indicator_period_target_document_link_title_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 255 | `result_indicator_period_target_document_link_description_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 256 | `result_indicator_period_target_document_link_description_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 257 | `result_indicator_period_target_document_link_category_code` | string | `string` | 60,772 | 0 | 100.00% |
| 258 | `result_indicator_period_target_document_link_language_code` | string | `string` | 60,772 | 0 | 100.00% |
| 259 | `result_indicator_period_target_document_link_document_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 260 | `result_indicator_period_actual_value` | string | `string` | 37,262 | 23,510 | 61.31% |
| 261 | `result_indicator_period_actual_location_ref` | string | `string` | 56,159 | 4,613 | 92.41% |
| 262 | `result_indicator_period_actual_dimension_name` | string | `string` | 56,183 | 4,589 | 92.45% |
| 263 | `result_indicator_period_actual_dimension_value` | string | `string` | 56,183 | 4,589 | 92.45% |
| 264 | `result_indicator_period_actual_comment_narrative` | string | `string` | 59,750 | 1,022 | 98.32% |
| 265 | `result_indicator_period_actual_comment_narrative_xml_lang` | string | `string` | 55,417 | 5,355 | 91.19% |
| 266 | `result_indicator_period_actual_document_link_url` | string | `string` | 60,772 | 0 | 100.00% |
| 267 | `result_indicator_period_actual_document_link_format` | string | `string` | 60,772 | 0 | 100.00% |
| 268 | `result_indicator_period_actual_document_link_title_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 269 | `result_indicator_period_actual_document_link_title_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 270 | `result_indicator_period_actual_document_link_description_narrative` | string | `string` | 60,772 | 0 | 100.00% |
| 271 | `result_indicator_period_actual_document_link_description_narrative_xml_lang` | string | `string` | 60,772 | 0 | 100.00% |
| 272 | `result_indicator_period_actual_document_link_category_code` | string | `string` | 60,772 | 0 | 100.00% |
| 273 | `result_indicator_period_actual_document_link_language_code` | string | `string` | 60,772 | 0 | 100.00% |
| 274 | `result_indicator_period_actual_document_link_document_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 275 | `crs_add_other_flags_code` | string | `string` | 60,762 | 10 | 99.98% |
| 276 | `crs_add_other_flags_significance` | string | `string` | 60,762 | 10 | 99.98% |
| 277 | `crs_add_loan_terms_rate_1` | string | `string` | 60,772 | 0 | 100.00% |
| 278 | `crs_add_loan_terms_rate_2` | string | `string` | 60,772 | 0 | 100.00% |
| 279 | `crs_add_loan_terms_repayment_type_code` | string | `string` | 60,772 | 0 | 100.00% |
| 280 | `crs_add_loan_terms_repayment_plan_code` | string | `string` | 60,772 | 0 | 100.00% |
| 281 | `crs_add_loan_terms_commitment_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 282 | `crs_add_loan_terms_repayment_first_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 283 | `crs_add_loan_terms_repayment_final_date_iso_date` | string | `string` | 60,772 | 0 | 100.00% |
| 284 | `crs_add_loan_status_year` | string | `string` | 60,772 | 0 | 100.00% |
| 285 | `crs_add_loan_status_currency` | string | `string` | 60,772 | 0 | 100.00% |
| 286 | `crs_add_loan_status_value_date` | string | `string` | 60,772 | 0 | 100.00% |
| 287 | `crs_add_loan_status_interest_received` | string | `string` | 60,772 | 0 | 100.00% |
| 288 | `crs_add_loan_status_principal_outstanding` | string | `string` | 60,772 | 0 | 100.00% |
| 289 | `crs_add_loan_status_principal_arrears` | string | `string` | 60,772 | 0 | 100.00% |
| 290 | `crs_add_loan_status_interest_arrears` | string | `string` | 60,772 | 0 | 100.00% |
| 291 | `crs_add_channel_code` | string | `int` | 60,731 | 41 | 99.93% |
| 292 | `fss_extraction_date` | string | `string` | 60,772 | 0 | 100.00% |
| 293 | `fss_priority` | string | `string` | 60,772 | 0 | 100.00% |
| 294 | `fss_phaseout_year` | string | `string` | 60,772 | 0 | 100.00% |
| 295 | `fss_forecast` | string | `string` | 60,772 | 0 | 100.00% |
| 296 | `fss_forecast_year` | string | `string` | 60,772 | 0 | 100.00% |
| 297 | `fss_forecast_currency` | string | `string` | 60,772 | 0 | 100.00% |
| 298 | `fss_forecast_value_date` | string | `string` | 60,772 | 0 | 100.00% |