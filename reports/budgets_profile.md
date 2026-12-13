# Dataset Profile: Budgets.csv

Generated: 2026-12-11T17:44:39

## 1. File & Format Metadata
- **File Path**: `D:\Myprojects\BDA495\Budgets.csv`
- **File Size**: 1,294,652,371 bytes (1234.68 MB / 1.2057 GB)
- **File Format**: CSV (RFC 4180 quoted, multi-value fields serialized with ',' and '\,')
- **Encoding**: UTF-8 (`utf8_valid_4mb_head=True`, `has_utf8_bom=False`)
- **Delimiter / Quoting**: `,` (comma), quote=`"`, escape=`"`
- **Line Endings**: LF (`\n`): True, CRLF (`\r\n`): False
- **Total Rows (PySpark multiLine=true)**: 63,169
- **Total Columns**: 267
- **Corrupt CSV Records**: 0

## 2. Important Column Mapping (Phase 2)

- **Activity identifier**: `iati_identifier`
- **Budget type**: `budget_type`
- **Budget status**: `budget_status`
- **Budget period start**: `budget_period_start_iso_date`
- **Budget period end**: `budget_period_end_iso_date`
- **Budget amount**: `budget_value`
- **Currency**: `budget_value_currency`, `default_currency`
- **Budget value date**: `budget_value_value_date`
- **Activity context columns also carried on Budget rows**: `reporting_org_ref`, `reporting_org_narrative`, `title_narrative`, `recipient_country_code`, `sector_code`, `activity_status_code`, `budget_not_provided`

## 3. Data Quality Summary
- **Exact Full-Row Duplicates (SHA-256 over all columns)**:
  - Duplicate groups: 22
  - Extra duplicate rows: 22
  - Total rows involved in duplicate groups: 44

## 4. Domain-Specific Validation & Distributions
```json
{
  "stats": {
    "null_ids": 0,
    "distinct_ids": 4754,
    "missing_budget_value": 0,
    "comma_separated_budget_value": 0,
    "non_numeric_budget_value": 0,
    "negative_budget_value": 540,
    "zero_budget_value": 28634,
    "positive_budget_value": 33995,
    "missing_budget_value_currency": 1836,
    "missing_effective_currency": 0,
    "invalid_start_date": "0",
    "invalid_end_date": "0",
    "missing_or_invalid_period_dates": "0",
    "end_before_start": 51,
    "min_start_date": "1900-01-01",
    "max_start_date": "9999-12-31",
    "min_end_date": "1900-01-01",
    "max_end_date": "2055-01-01"
  },
  "key_duplicate_stats": {
    "dup_groups": 101,
    "extra_rows": 101
  },
  "budget_type_distribution": [
    {
      "budget_type": "2",
      "count": 32251
    },
    {
      "budget_type": "1",
      "count": 30197
    },
    {
      "budget_type": "<NULL>",
      "count": 721
    }
  ],
  "budget_status_distribution": [
    {
      "budget_status": "1",
      "count": 54277
    },
    {
      "budget_status": "2",
      "count": 5379
    },
    {
      "budget_status": "<NULL>",
      "count": 3513
    }
  ],
  "effective_currency_top30": [
    {
      "effective_currency": "USD",
      "row_count": 54572,
      "total_amount": 134810868374.18996
    },
    {
      "effective_currency": "GBP",
      "row_count": 4297,
      "total_amount": 2430726395.3165293
    },
    {
      "effective_currency": "EUR",
      "row_count": 3051,
      "total_amount": 11982728789.020054
    },
    {
      "effective_currency": "CAD",
      "row_count": 786,
      "total_amount": 2338540756.9800005
    },
    {
      "effective_currency": "DKK",
      "row_count": 200,
      "total_amount": 99965991.0
    },
    {
      "effective_currency": "NOK",
      "row_count": 200,
      "total_amount": 546292491.0
    },
    {
      "effective_currency": "INR",
      "row_count": 24,
      "total_amount": 1208630504.0
    },
    {
      "effective_currency": "AUD",
      "row_count": 17,
      "total_amount": 19435416.0
    },
    {
      "effective_currency": "KRW",
      "row_count": 10,
      "total_amount": 1636981352.0
    },
    {
      "effective_currency": "SEK",
      "row_count": 8,
      "total_amount": 34355440.0
    },
    {
      "effective_currency": "PKR",
      "row_count": 4,
      "total_amount": 797452.0
    }
  ],
  "start_year_distribution": [
    {
      "start_year": 1900,
      "count": 38
    },
    {
      "start_year": 1990,
      "count": 2
    },
    {
      "start_year": 1992,
      "count": 1
    },
    {
      "start_year": 1993,
      "count": 4
    },
    {
      "start_year": 1994,
      "count": 6
    },
    {
      "start_year": 1995,
      "count": 3
    },
    {
      "start_year": 1996,
      "count": 2
    },
    {
      "start_year": 1997,
      "count": 2
    },
    {
      "start_year": 1998,
      "count": 2
    },
    {
      "start_year": 2000,
      "count": 3
    },
    {
      "start_year": 2001,
      "count": 7
    },
    {
      "start_year": 2002,
      "count": 4
    },
    {
      "start_year": 2003,
      "count": 10
    },
    {
      "start_year": 2004,
      "count": 24
    },
    {
      "start_year": 2005,
      "count": 101
    },
    {
      "start_year": 2006,
      "count": 205
    },
    {
      "start_year": 2007,
      "count": 383
    },
    {
      "start_year": 2008,
      "count": 465
    },
    {
      "start_year": 2009,
      "count": 631
    },
    {
      "start_year": 2010,
      "count": 957
    },
    {
      "start_year": 2011,
      "count": 1304
    },
    {
      "start_year": 2012,
      "count": 6201
    },
    {
      "start_year": 2013,
      "count": 2102
    },
    {
      "start_year": 2014,
      "count": 2538
    },
    {
      "start_year": 2015,
      "count": 2894
    },
    {
      "start_year": 2016,
      "count": 2964
    },
    {
      "start_year": 2017,
      "count": 3332
    },
    {
      "start_year": 2018,
      "count": 3295
    },
    {
      "start_year": 2019,
      "count": 3353
    },
    {
      "start_year": 2020,
      "count": 3558
    },
    {
      "start_year": 2021,
      "count": 3940
    },
    {
      "start_year": 2022,
      "count": 3741
    },
    {
      "start_year": 2023,
      "count": 3804
    },
    {
      "start_year": 2024,
      "count": 3702
    },
    {
      "start_year": 2025,
      "count": 3468
    },
    {
      "start_year": 2026,
      "count": 3774
    },
    {
      "start_year": 2027,
      "count": 2539
    },
    {
      "start_year": 2028,
      "count": 1458
    },
    {
      "start_year": 2029,
      "count": 992
    },
    {
      "start_year": 2030,
      "count": 724
    },
    {
      "start_year": 2031,
      "count": 363
    },
    {
      "start_year": 2032,
      "count": 84
    },
    {
      "start_year": 2033,
      "count": 19
    },
    {
      "start_year": 2034,
      "count": 9
    },
    {
      "start_year": 2035,
      "count": 8
    },
    {
      "start_year": 2036,
      "count": 8
    },
    {
      "start_year": 2037,
      "count": 8
    },
    {
      "start_year": 2038,
      "count": 8
    },
    {
      "start_year": 2039,
      "count": 8
    },
    {
      "start_year": 2040,
      "count": 8
    },
    {
      "start_year": 2041,
      "count": 8
    },
    {
      "start_year": 2042,
      "count": 8
    },
    {
      "start_year": 2043,
      "count": 8
    },
    {
      "start_year": 2044,
      "count": 8
    },
    {
      "start_year": 2045,
      "count": 8
    },
    {
      "start_year": 2046,
      "count": 8
    },
    {
      "start_year": 2047,
      "count": 8
    },
    {
      "start_year": 2048,
      "count": 8
    },
    {
      "start_year": 2049,
      "count": 8
    },
    {
      "start_year": 2050,
      "count": 8
    },
    {
      "start_year": 2051,
      "count": 8
    },
    {
      "start_year": 2052,
      "count": 8
    },
    {
      "start_year": 2053,
      "count": 8
    },
    {
      "start_year": 2054,
      "count": 8
    },
    {
      "start_year": 9999,
      "count": 1
    }
  ],
  "period_length_distribution": [
    {
      "period_bucket": "monthly (~<=35d)",
      "count": 43397
    },
    {
      "period_bucket": "quarterly (36-100d)",
      "count": 10686
    },
    {
      "period_bucket": "annual (201-370d)",
      "count": 8298
    },
    {
      "period_bucket": "multi-year (>370d)",
      "count": 556
    },
    {
      "period_bucket": "half-year (101-200d)",
      "count": 181
    },
    {
      "period_bucket": "negative (<0d)",
      "count": 51
    }
  ],
  "rows_per_activity": {
    "min_rows": 1.0,
    "median_rows": 3.0,
    "p95_rows": 38.0,
    "max_rows": 314.0,
    "avg_rows": 13.29
  }
}
```

## 5. Sample Records (Key Columns, Truncated to 120 Chars)
```json
[
  {
    "iati_identifier": "44000-P071160",
    "budget_type": "1",
    "budget_status": "1",
    "budget_period_start_iso_date": "2006-08-01T00:00:00Z",
    "budget_period_end_iso_date": "2006-08-31T00:00:00Z",
    "budget_value": "0.0",
    "budget_value_currency": "USD",
    "default_currency": "USD",
    "budget_value_value_date": "2006-08-31T00:00:00Z",
    "reporting_org_ref": "44000",
    "reporting_org_narrative": "World Bank",
    "title_narrative": "IN: Karnataka Health System Dev",
    "recipient_country_code": "IN",
    "sector_code": "12110,12250,12263,13020,16011,FD,HG,SA,BH,000062,000522,000637,000023,000623,000063,000635,000522,000063,000062",
    "activity_status_code": "3",
    "budget_not_provided": null
  },
  {
    "iati_identifier": "44000-P071160",
    "budget_type": "1",
    "budget_status": "1",
    "budget_period_start_iso_date": "2006-09-01T00:00:00Z",
    "budget_period_end_iso_date": "2006-09-30T00:00:00Z",
    "budget_value": "0.0",
    "budget_value_currency": "USD",
    "default_currency": "USD",
    "budget_value_value_date": "2006-09-30T00:00:00Z",
    "reporting_org_ref": "44000",
    "reporting_org_narrative": "World Bank",
    "title_narrative": "IN: Karnataka Health System Dev",
    "recipient_country_code": "IN",
    "sector_code": "12110,12250,12263,13020,16011,FD,HG,SA,BH,000062,000522,000637,000023,000623,000063,000635,000522,000063,000062",
    "activity_status_code": "3",
    "budget_not_provided": null
  },
  {
    "iati_identifier": "44000-P071160",
    "budget_type": "1",
    "budget_status": "1",
    "budget_period_start_iso_date": "2006-10-01T00:00:00Z",
    "budget_period_end_iso_date": "2006-10-31T00:00:00Z",
    "budget_value": "0.0",
    "budget_value_currency": "USD",
    "default_currency": "USD",
    "budget_value_value_date": "2006-10-31T00:00:00Z",
    "reporting_org_ref": "44000",
    "reporting_org_narrative": "World Bank",
    "title_narrative": "IN: Karnataka Health System Dev",
    "recipient_country_code": "IN",
    "sector_code": "12110,12250,12263,13020,16011,FD,HG,SA,BH,000062,000522,000637,000023,000623,000063,000635,000522,000063,000062",
    "activity_status_code": "3",
    "budget_not_provided": null
  },
  {
    "iati_identifier": "44000-P071160",
    "budget_type": "1",
    "budget_status": "1",
    "budget_period_start_iso_date": "2006-11-01T00:00:00Z",
    "budget_period_end_iso_date": "2006-11-30T00:00:00Z",
    "budget_value": "0.0",
    "budget_value_currency": "USD",
    "default_currency": "USD",
    "budget_value_value_date": "2006-11-30T00:00:00Z",
    "reporting_org_ref": "44000",
    "reporting_org_narrative": "World Bank",
    "title_narrative": "IN: Karnataka Health System Dev",
    "recipient_country_code": "IN",
    "sector_code": "12110,12250,12263,13020,16011,FD,HG,SA,BH,000062,000522,000637,000023,000623,000063,000635,000522,000063,000062",
    "activity_status_code": "3",
    "budget_not_provided": null
  },
  {
    "iati_identifier": "44000-P071160",
    "budget_type": "1",
    "budget_status": "1",
    "budget_period_start_iso_date": "2006-12-01T00:00:00Z",
    "budget_period_end_iso_date": "2006-12-31T00:00:00Z",
    "budget_value": "0.0",
    "budget_value_currency": "USD",
    "default_currency": "USD",
    "budget_value_value_date": "2006-12-31T00:00:00Z",
    "reporting_org_ref": "44000",
    "reporting_org_narrative": "World Bank",
    "title_narrative": "IN: Karnataka Health System Dev",
    "recipient_country_code": "IN",
    "sector_code": "12110,12250,12263,13020,16011,FD,HG,SA,BH,000062,000522,000637,000023,000623,000063,000635,000522,000063,000062",
    "activity_status_code": "3",
    "budget_not_provided": null
  }
]
```

## 6. Complete Schema, Inferred PySpark Types, and Missing Value Profile

| # | Column Name | Raw CSV Type | Spark Inferred Type (Sample) | Missing Count | Non-Missing Count | Missing % |
|---:|---|---|---|---:|---:|---:|
| 1 | `dataset_version` | string | `double` | 0 | 63,169 | 0.00% |
| 2 | `dataset_generated_datetime` | string | `timestamp` | 364 | 62,805 | 0.58% |
| 3 | `dataset_linked_data_default` | string | `string` | 62,774 | 395 | 99.37% |
| 4 | `last_updated_datetime` | string | `timestamp` | 3,546 | 59,623 | 5.61% |
| 5 | `xml_lang` | string | `string` | 1,274 | 61,895 | 2.02% |
| 6 | `default_currency` | string | `string` | 577 | 62,592 | 0.91% |
| 7 | `humanitarian` | string | `boolean` | 49,836 | 13,333 | 78.89% |
| 8 | `hierarchy` | string | `int` | 3,065 | 60,104 | 4.85% |
| 9 | `linked_data_uri` | string | `string` | 63,083 | 86 | 99.86% |
| 10 | `budget_not_provided` | string | `string` | 63,169 | 0 | 100.00% |
| 11 | `iati_identifier` | string | `string` | 0 | 63,169 | 0.00% |
| 12 | `reporting_org_ref` | string | `string` | 0 | 63,169 | 0.00% |
| 13 | `reporting_org_type` | string | `int` | 0 | 63,169 | 0.00% |
| 14 | `reporting_org_secondary_reporter` | string | `boolean` | 50,837 | 12,332 | 80.48% |
| 15 | `reporting_org_narrative` | string | `string` | 0 | 63,169 | 0.00% |
| 16 | `reporting_org_narrative_xml_lang` | string | `string` | 8,559 | 54,610 | 13.55% |
| 17 | `title_narrative` | string | `string` | 0 | 63,169 | 0.00% |
| 18 | `title_narrative_xml_lang` | string | `string` | 52,397 | 10,772 | 82.95% |
| 19 | `description_type` | string | `string` | 522 | 62,647 | 0.83% |
| 20 | `description_narrative` | string | `string` | 42,957 | 20,212 | 68.00% |
| 21 | `description_narrative_xml_lang` | string | `string` | 52,077 | 11,092 | 82.44% |
| 22 | `participating_org_ref` | string | `string` | 260 | 62,909 | 0.41% |
| 23 | `participating_org_type` | string | `string` | 12 | 63,157 | 0.02% |
| 24 | `participating_org_role` | string | `string` | 0 | 63,169 | 0.00% |
| 25 | `participating_org_activity_id` | string | `string` | 53,785 | 9,384 | 85.14% |
| 26 | `participating_org_crs_channel_code` | string | `string` | 58,578 | 4,591 | 92.73% |
| 27 | `participating_org_narrative` | string | `string` | 49 | 63,120 | 0.08% |
| 28 | `participating_org_narrative_xml_lang` | string | `string` | 51,700 | 11,469 | 81.84% |
| 29 | `other_identifier_ref` | string | `string` | 51,461 | 11,708 | 81.47% |
| 30 | `other_identifier_type` | string | `string` | 51,461 | 11,708 | 81.47% |
| 31 | `other_identifier_owner_org_ref` | string | `string` | 60,857 | 2,312 | 96.34% |
| 32 | `other_identifier_owner_org_narrative` | string | `string` | 52,429 | 10,740 | 83.00% |
| 33 | `other_identifier_owner_org_narrative_xml_lang` | string | `string` | 54,916 | 8,253 | 86.94% |
| 34 | `activity_status_code` | string | `int` | 0 | 63,169 | 0.00% |
| 35 | `activity_date_type` | string | `string` | 0 | 63,169 | 0.00% |
| 36 | `activity_date_iso_date` | string | `string` | 0 | 63,169 | 0.00% |
| 37 | `activity_date_narrative` | string | `string` | 15,627 | 47,542 | 24.74% |
| 38 | `activity_date_narrative_xml_lang` | string | `string` | 54,802 | 8,367 | 86.75% |
| 39 | `contact_info_type` | string | `string` | 1,016 | 62,153 | 1.61% |
| 40 | `contact_info_organisation_narrative` | string | `string` | 5,190 | 57,979 | 8.22% |
| 41 | `contact_info_organisation_narrative_xml_lang` | string | `string` | 54,081 | 9,088 | 85.61% |
| 42 | `contact_info_department_narrative` | string | `string` | 61,149 | 2,020 | 96.80% |
| 43 | `contact_info_department_narrative_xml_lang` | string | `string` | 55,087 | 8,082 | 87.21% |
| 44 | `contact_info_person_name_narrative` | string | `string` | 19,825 | 43,344 | 31.38% |
| 45 | `contact_info_person_name_narrative_xml_lang` | string | `string` | 55,237 | 7,932 | 87.44% |
| 46 | `contact_info_job_title_narrative` | string | `string` | 62,845 | 324 | 99.49% |
| 47 | `contact_info_job_title_narrative_xml_lang` | string | `string` | 55,227 | 7,942 | 87.43% |
| 48 | `contact_info_telephone` | string | `string` | 10,073 | 53,096 | 15.95% |
| 49 | `contact_info_email` | string | `string` | 1,029 | 62,140 | 1.63% |
| 50 | `contact_info_website` | string | `string` | 50,501 | 12,668 | 79.95% |
| 51 | `contact_info_mailing_address_narrative` | string | `string` | 2,646 | 60,523 | 4.19% |
| 52 | `contact_info_mailing_address_narrative_xml_lang` | string | `string` | 53,823 | 9,346 | 85.20% |
| 53 | `activity_scope_code` | string | `int` | 46,229 | 16,940 | 73.18% |
| 54 | `recipient_country_code` | string | `string` | 0 | 63,169 | 0.00% |
| 55 | `recipient_country_percentage` | string | `string` | 1,671 | 61,498 | 2.65% |
| 56 | `recipient_country_narrative` | string | `string` | 7,547 | 55,622 | 11.95% |
| 57 | `recipient_country_narrative_xml_lang` | string | `string` | 10,344 | 52,825 | 16.38% |
| 58 | `recipient_region_code` | string | `string` | 54,595 | 8,574 | 86.43% |
| 59 | `recipient_region_vocabulary` | string | `string` | 54,620 | 8,549 | 86.47% |
| 60 | `recipient_region_vocabulary_uri` | string | `string` | 63,169 | 0 | 100.00% |
| 61 | `recipient_region_percentage` | string | `string` | 54,600 | 8,569 | 86.43% |
| 62 | `recipient_region_narrative` | string | `string` | 55,246 | 7,923 | 87.46% |
| 63 | `recipient_region_narrative_xml_lang` | string | `string` | 55,270 | 7,899 | 87.50% |
| 64 | `location_ref` | string | `string` | 61,053 | 2,116 | 96.65% |
| 65 | `location_location_reach_code` | string | `string` | 7,095 | 56,074 | 11.23% |
| 66 | `location_location_id_code` | string | `string` | 16,983 | 46,186 | 26.89% |
| 67 | `location_location_id_vocabulary` | string | `string` | 10,698 | 52,471 | 16.94% |
| 68 | `location_name_narrative` | string | `string` | 6,600 | 56,569 | 10.45% |
| 69 | `location_name_narrative_xml_lang` | string | `string` | 54,863 | 8,306 | 86.85% |
| 70 | `location_description_narrative` | string | `string` | 50,151 | 13,018 | 79.39% |
| 71 | `location_description_narrative_xml_lang` | string | `string` | 54,999 | 8,170 | 87.07% |
| 72 | `location_activity_description_narrative` | string | `string` | 62,941 | 228 | 99.64% |
| 73 | `location_activity_description_narrative_xml_lang` | string | `string` | 55,253 | 7,916 | 87.47% |
| 74 | `location_administrative_code` | string | `string` | 60,930 | 2,239 | 96.46% |
| 75 | `location_administrative_vocabulary` | string | `string` | 54,645 | 8,524 | 86.51% |
| 76 | `location_administrative_level` | string | `string` | 54,721 | 8,448 | 86.63% |
| 77 | `location_point_srsName` | string | `string` | 8,365 | 54,804 | 13.24% |
| 78 | `location_point_pos` | string | `string` | 8,390 | 54,779 | 13.28% |
| 79 | `location_exactness_code` | string | `string` | 7,376 | 55,793 | 11.68% |
| 80 | `location_location_class_code` | string | `string` | 10,717 | 52,452 | 16.97% |
| 81 | `location_feature_designation_code` | string | `string` | 53,522 | 9,647 | 84.73% |
| 82 | `sector_vocabulary` | string | `string` | 932 | 62,237 | 1.48% |
| 83 | `sector_vocabulary_uri` | string | `string` | 8,716 | 54,453 | 13.80% |
| 84 | `sector_code` | string | `string` | 8 | 63,161 | 0.01% |
| 85 | `sector_percentage` | string | `string` | 2,813 | 60,356 | 4.45% |
| 86 | `sector_narrative` | string | `string` | 6,430 | 56,739 | 10.18% |
| 87 | `sector_narrative_xml_lang` | string | `string` | 53,694 | 9,475 | 85.00% |
| 88 | `tag_code` | string | `string` | 58,385 | 4,784 | 92.43% |
| 89 | `tag_vocabulary` | string | `string` | 58,385 | 4,784 | 92.43% |
| 90 | `tag_vocabulary_uri` | string | `string` | 62,588 | 581 | 99.08% |
| 91 | `tag_narrative` | string | `string` | 62,138 | 1,031 | 98.37% |
| 92 | `tag_narrative_xml_lang` | string | `string` | 62,914 | 255 | 99.60% |
| 93 | `country_budget_items_vocabulary` | string | `int` | 52,411 | 10,758 | 82.97% |
| 94 | `country_budget_items_budget_item_code` | string | `string` | 52,411 | 10,758 | 82.97% |
| 95 | `country_budget_items_budget_item_percentage` | string | `string` | 52,411 | 10,758 | 82.97% |
| 96 | `country_budget_items_budget_item_description_narrative` | string | `string` | 52,411 | 10,758 | 82.97% |
| 97 | `country_budget_items_budget_item_description_narrative_xml_lang` | string | `string` | 55,026 | 8,143 | 87.11% |
| 98 | `humanitarian_scope_type` | string | `string` | 60,391 | 2,778 | 95.60% |
| 99 | `humanitarian_scope_vocabulary` | string | `string` | 60,391 | 2,778 | 95.60% |
| 100 | `humanitarian_scope_vocabulary_uri` | string | `string` | 63,156 | 13 | 99.98% |
| 101 | `humanitarian_scope_code` | string | `string` | 60,408 | 2,761 | 95.63% |
| 102 | `humanitarian_scope_narrative` | string | `string` | 63,158 | 11 | 99.98% |
| 103 | `humanitarian_scope_narrative_xml_lang` | string | `string` | 63,159 | 10 | 99.98% |
| 104 | `policy_marker_vocabulary` | string | `string` | 48,134 | 15,035 | 76.20% |
| 105 | `policy_marker_vocabulary_uri` | string | `string` | 63,041 | 128 | 99.80% |
| 106 | `policy_marker_code` | string | `string` | 47,846 | 15,323 | 75.74% |
| 107 | `policy_marker_significance` | string | `string` | 47,908 | 15,261 | 75.84% |
| 108 | `policy_marker_narrative` | string | `string` | 61,762 | 1,407 | 97.77% |
| 109 | `policy_marker_narrative_xml_lang` | string | `string` | 54,602 | 8,567 | 86.44% |
| 110 | `collaboration_type_code` | string | `int` | 1,458 | 61,711 | 2.31% |
| 111 | `default_flow_type_code` | string | `int` | 44,346 | 18,823 | 70.20% |
| 112 | `default_finance_type_code` | string | `int` | 44,159 | 19,010 | 69.91% |
| 113 | `default_aid_type_code` | string | `string` | 828 | 62,341 | 1.31% |
| 114 | `default_aid_type_vocabulary` | string | `int` | 58,419 | 4,750 | 92.48% |
| 115 | `default_tied_status_code` | string | `int` | 696 | 62,473 | 1.10% |
| 116 | `budget_type` | string | `int` | 721 | 62,448 | 1.14% |
| 117 | `budget_status` | string | `int` | 3,513 | 59,656 | 5.56% |
| 118 | `budget_period_start_iso_date` | string | `timestamp` | 0 | 63,169 | 0.00% |
| 119 | `budget_period_end_iso_date` | string | `timestamp` | 0 | 63,169 | 0.00% |
| 120 | `budget_value` | string | `double` | 0 | 63,169 | 0.00% |
| 121 | `budget_value_currency` | string | `string` | 1,836 | 61,333 | 2.91% |
| 122 | `budget_value_value_date` | string | `timestamp` | 0 | 63,169 | 0.00% |
| 123 | `planned_disbursement_type` | string | `string` | 52,338 | 10,831 | 82.85% |
| 124 | `planned_disbursement_period_start_iso_date` | string | `string` | 51,697 | 11,472 | 81.84% |
| 125 | `planned_disbursement_period_end_iso_date` | string | `string` | 51,697 | 11,472 | 81.84% |
| 126 | `planned_disbursement_value` | string | `string` | 51,697 | 11,472 | 81.84% |
| 127 | `planned_disbursement_value_currency` | string | `string` | 52,766 | 10,403 | 83.53% |
| 128 | `planned_disbursement_value_value_date` | string | `string` | 51,697 | 11,472 | 81.84% |
| 129 | `planned_disbursement_provider_org_ref` | string | `string` | 52,781 | 10,388 | 83.56% |
| 130 | `planned_disbursement_provider_org_provider_activity_id` | string | `string` | 59,152 | 4,017 | 93.64% |
| 131 | `planned_disbursement_provider_org_type` | string | `string` | 52,349 | 10,820 | 82.87% |
| 132 | `planned_disbursement_provider_org_narrative` | string | `string` | 60,248 | 2,921 | 95.38% |
| 133 | `planned_disbursement_provider_org_narrative_xml_lang` | string | `string` | 54,703 | 8,466 | 86.60% |
| 134 | `planned_disbursement_receiver_org_ref` | string | `string` | 58,321 | 4,848 | 92.33% |
| 135 | `planned_disbursement_receiver_org_receiver_activity_id` | string | `string` | 59,843 | 3,326 | 94.73% |
| 136 | `planned_disbursement_receiver_org_type` | string | `string` | 57,325 | 5,844 | 90.75% |
| 137 | `planned_disbursement_receiver_org_narrative` | string | `string` | 60,651 | 2,518 | 96.01% |
| 138 | `planned_disbursement_receiver_org_narrative_xml_lang` | string | `string` | 54,703 | 8,466 | 86.60% |
| 139 | `capital_spend_percentage` | string | `double` | 5,903 | 57,266 | 9.34% |
| 140 | `document_link_url` | string | `string` | 5,861 | 57,308 | 9.28% |
| 141 | `document_link_format` | string | `string` | 5,861 | 57,308 | 9.28% |
| 142 | `document_link_title_narrative` | string | `string` | 5,861 | 57,308 | 9.28% |
| 143 | `document_link_title_narrative_xml_lang` | string | `string` | 52,450 | 10,719 | 83.03% |
| 144 | `document_link_description_narrative` | string | `string` | 62,385 | 784 | 98.76% |
| 145 | `document_link_description_narrative_xml_lang` | string | `string` | 62,556 | 613 | 99.03% |
| 146 | `document_link_category_code` | string | `string` | 5,861 | 57,308 | 9.28% |
| 147 | `document_link_language_code` | string | `string` | 49,953 | 13,216 | 79.08% |
| 148 | `document_link_document_date_iso_date` | string | `string` | 54,147 | 9,022 | 85.72% |
| 149 | `related_activity_ref` | string | `string` | 49,596 | 13,573 | 78.51% |
| 150 | `related_activity_type` | string | `string` | 49,596 | 13,573 | 78.51% |
| 151 | `legacy_data_name` | string | `string` | 63,130 | 39 | 99.94% |
| 152 | `legacy_data_value` | string | `string` | 63,130 | 39 | 99.94% |
| 153 | `legacy_data_iati_equivalent` | string | `string` | 63,169 | 0 | 100.00% |
| 154 | `conditions_attached` | string | `boolean` | 52,500 | 10,669 | 83.11% |
| 155 | `conditions_condition_type` | string | `string` | 53,893 | 9,276 | 85.32% |
| 156 | `conditions_condition_narrative` | string | `string` | 53,893 | 9,276 | 85.32% |
| 157 | `conditions_condition_narrative_xml_lang` | string | `string` | 54,375 | 8,794 | 86.08% |
| 158 | `result_type` | string | `string` | 11,297 | 51,872 | 17.88% |
| 159 | `result_aggregation_status` | string | `string` | 11,850 | 51,319 | 18.76% |
| 160 | `result_title_narrative` | string | `string` | 11,297 | 51,872 | 17.88% |
| 161 | `result_title_narrative_xml_lang` | string | `string` | 54,793 | 8,376 | 86.74% |
| 162 | `result_description_narrative` | string | `string` | 54,990 | 8,179 | 87.05% |
| 163 | `result_description_narrative_xml_lang` | string | `string` | 55,166 | 8,003 | 87.33% |
| 164 | `result_document_link_url` | string | `string` | 63,008 | 161 | 99.75% |
| 165 | `result_document_link_format` | string | `string` | 63,008 | 161 | 99.75% |
| 166 | `result_document_link_title_narrative` | string | `string` | 63,008 | 161 | 99.75% |
| 167 | `result_document_link_title_narrative_xml_lang` | string | `string` | 63,018 | 151 | 99.76% |
| 168 | `result_document_link_description_narrative` | string | `string` | 63,159 | 10 | 99.98% |
| 169 | `result_document_link_description_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 170 | `result_document_link_category_code` | string | `string` | 63,008 | 161 | 99.75% |
| 171 | `result_document_link_language_code` | string | `string` | 63,169 | 0 | 100.00% |
| 172 | `result_document_link_document_date_iso_date` | string | `string` | 63,154 | 15 | 99.98% |
| 173 | `result_reference_code` | string | `string` | 63,020 | 149 | 99.76% |
| 174 | `result_reference_vocabulary` | string | `string` | 63,020 | 149 | 99.76% |
| 175 | `result_reference_vocabulary_uri` | string | `string` | 63,023 | 146 | 99.77% |
| 176 | `result_indicator_measure` | string | `string` | 13,382 | 49,787 | 21.18% |
| 177 | `result_indicator_ascending` | string | `string` | 11,979 | 51,190 | 18.96% |
| 178 | `result_indicator_aggregation_status` | string | `string` | 63,024 | 145 | 99.77% |
| 179 | `result_indicator_title_narrative` | string | `string` | 11,297 | 51,872 | 17.88% |
| 180 | `result_indicator_title_narrative_xml_lang` | string | `string` | 54,803 | 8,366 | 86.76% |
| 181 | `result_indicator_description_narrative` | string | `string` | 62,451 | 718 | 98.86% |
| 182 | `result_indicator_description_narrative_xml_lang` | string | `string` | 55,028 | 8,141 | 87.11% |
| 183 | `result_indicator_document_link_url` | string | `string` | 63,169 | 0 | 100.00% |
| 184 | `result_indicator_document_link_format` | string | `string` | 63,169 | 0 | 100.00% |
| 185 | `result_indicator_document_link_title_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 186 | `result_indicator_document_link_title_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 187 | `result_indicator_document_link_description_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 188 | `result_indicator_document_link_description_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 189 | `result_indicator_document_link_category_code` | string | `string` | 63,169 | 0 | 100.00% |
| 190 | `result_indicator_document_link_language_code` | string | `string` | 63,169 | 0 | 100.00% |
| 191 | `result_indicator_document_link_document_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 192 | `result_indicator_reference_vocabulary` | string | `string` | 55,137 | 8,032 | 87.28% |
| 193 | `result_indicator_reference_code` | string | `string` | 55,137 | 8,032 | 87.28% |
| 194 | `result_indicator_reference_indicator_uri` | string | `string` | 57,256 | 5,913 | 90.64% |
| 195 | `result_indicator_baseline_iso_date` | string | `string` | 20,050 | 43,119 | 31.74% |
| 196 | `result_indicator_baseline_year` | string | `string` | 11,887 | 51,282 | 18.82% |
| 197 | `result_indicator_baseline_value` | string | `string` | 13,081 | 50,088 | 20.71% |
| 198 | `result_indicator_baseline_location_ref` | string | `string` | 63,156 | 13 | 99.98% |
| 199 | `result_indicator_baseline_dimension_name` | string | `string` | 63,163 | 6 | 99.99% |
| 200 | `result_indicator_baseline_dimension_value` | string | `string` | 63,163 | 6 | 99.99% |
| 201 | `result_indicator_baseline_document_link_url` | string | `string` | 63,169 | 0 | 100.00% |
| 202 | `result_indicator_baseline_document_link_format` | string | `string` | 63,169 | 0 | 100.00% |
| 203 | `result_indicator_baseline_document_link_title_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 204 | `result_indicator_baseline_document_link_title_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 205 | `result_indicator_baseline_document_link_description_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 206 | `result_indicator_baseline_document_link_description_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 207 | `result_indicator_baseline_document_link_category_code` | string | `string` | 63,169 | 0 | 100.00% |
| 208 | `result_indicator_baseline_document_link_language_code` | string | `string` | 63,169 | 0 | 100.00% |
| 209 | `result_indicator_baseline_document_link_document_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 210 | `result_indicator_baseline_comment_narrative` | string | `string` | 61,866 | 1,303 | 97.94% |
| 211 | `result_indicator_baseline_comment_narrative_xml_lang` | string | `string` | 55,198 | 7,971 | 87.38% |
| 212 | `result_indicator_period_period_start_iso_date` | string | `string` | 11,516 | 51,653 | 18.23% |
| 213 | `result_indicator_period_period_end_iso_date` | string | `string` | 11,516 | 51,653 | 18.23% |
| 214 | `result_indicator_period_target_value` | string | `string` | 13,604 | 49,565 | 21.54% |
| 215 | `result_indicator_period_target_location_ref` | string | `string` | 57,367 | 5,802 | 90.82% |
| 216 | `result_indicator_period_target_dimension_name` | string | `string` | 57,373 | 5,796 | 90.82% |
| 217 | `result_indicator_period_target_dimension_value` | string | `string` | 57,373 | 5,796 | 90.82% |
| 218 | `result_indicator_period_target_comment_narrative` | string | `string` | 27,470 | 35,699 | 43.49% |
| 219 | `result_indicator_period_target_comment_narrative_xml_lang` | string | `string` | 55,229 | 7,940 | 87.43% |
| 220 | `result_indicator_period_target_document_link_url` | string | `string` | 63,169 | 0 | 100.00% |
| 221 | `result_indicator_period_target_document_link_format` | string | `string` | 63,169 | 0 | 100.00% |
| 222 | `result_indicator_period_target_document_link_title_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 223 | `result_indicator_period_target_document_link_title_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 224 | `result_indicator_period_target_document_link_description_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 225 | `result_indicator_period_target_document_link_description_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 226 | `result_indicator_period_target_document_link_category_code` | string | `string` | 63,169 | 0 | 100.00% |
| 227 | `result_indicator_period_target_document_link_language_code` | string | `string` | 63,169 | 0 | 100.00% |
| 228 | `result_indicator_period_target_document_link_document_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 229 | `result_indicator_period_actual_value` | string | `string` | 12,717 | 50,452 | 20.13% |
| 230 | `result_indicator_period_actual_location_ref` | string | `string` | 57,364 | 5,805 | 90.81% |
| 231 | `result_indicator_period_actual_dimension_name` | string | `string` | 57,372 | 5,797 | 90.82% |
| 232 | `result_indicator_period_actual_dimension_value` | string | `string` | 57,372 | 5,797 | 90.82% |
| 233 | `result_indicator_period_actual_comment_narrative` | string | `string` | 61,580 | 1,589 | 97.48% |
| 234 | `result_indicator_period_actual_comment_narrative_xml_lang` | string | `string` | 55,217 | 7,952 | 87.41% |
| 235 | `result_indicator_period_actual_document_link_url` | string | `string` | 63,169 | 0 | 100.00% |
| 236 | `result_indicator_period_actual_document_link_format` | string | `string` | 63,169 | 0 | 100.00% |
| 237 | `result_indicator_period_actual_document_link_title_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 238 | `result_indicator_period_actual_document_link_title_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 239 | `result_indicator_period_actual_document_link_description_narrative` | string | `string` | 63,169 | 0 | 100.00% |
| 240 | `result_indicator_period_actual_document_link_description_narrative_xml_lang` | string | `string` | 63,169 | 0 | 100.00% |
| 241 | `result_indicator_period_actual_document_link_category_code` | string | `string` | 63,169 | 0 | 100.00% |
| 242 | `result_indicator_period_actual_document_link_language_code` | string | `string` | 63,169 | 0 | 100.00% |
| 243 | `result_indicator_period_actual_document_link_document_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 244 | `crs_add_other_flags_code` | string | `string` | 63,169 | 0 | 100.00% |
| 245 | `crs_add_other_flags_significance` | string | `string` | 63,169 | 0 | 100.00% |
| 246 | `crs_add_loan_terms_rate_1` | string | `string` | 63,169 | 0 | 100.00% |
| 247 | `crs_add_loan_terms_rate_2` | string | `string` | 63,169 | 0 | 100.00% |
| 248 | `crs_add_loan_terms_repayment_type_code` | string | `string` | 63,169 | 0 | 100.00% |
| 249 | `crs_add_loan_terms_repayment_plan_code` | string | `string` | 63,169 | 0 | 100.00% |
| 250 | `crs_add_loan_terms_commitment_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 251 | `crs_add_loan_terms_repayment_first_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 252 | `crs_add_loan_terms_repayment_final_date_iso_date` | string | `string` | 63,169 | 0 | 100.00% |
| 253 | `crs_add_loan_status_year` | string | `string` | 63,169 | 0 | 100.00% |
| 254 | `crs_add_loan_status_currency` | string | `string` | 63,169 | 0 | 100.00% |
| 255 | `crs_add_loan_status_value_date` | string | `string` | 63,169 | 0 | 100.00% |
| 256 | `crs_add_loan_status_interest_received` | string | `string` | 63,169 | 0 | 100.00% |
| 257 | `crs_add_loan_status_principal_outstanding` | string | `string` | 63,169 | 0 | 100.00% |
| 258 | `crs_add_loan_status_principal_arrears` | string | `string` | 63,169 | 0 | 100.00% |
| 259 | `crs_add_loan_status_interest_arrears` | string | `string` | 63,169 | 0 | 100.00% |
| 260 | `crs_add_channel_code` | string | `string` | 63,165 | 4 | 99.99% |
| 261 | `fss_extraction_date` | string | `string` | 63,169 | 0 | 100.00% |
| 262 | `fss_priority` | string | `string` | 63,169 | 0 | 100.00% |
| 263 | `fss_phaseout_year` | string | `string` | 63,169 | 0 | 100.00% |
| 264 | `fss_forecast` | string | `string` | 63,169 | 0 | 100.00% |
| 265 | `fss_forecast_year` | string | `string` | 63,169 | 0 | 100.00% |
| 266 | `fss_forecast_currency` | string | `string` | 63,169 | 0 | 100.00% |
| 267 | `fss_forecast_value_date` | string | `string` | 63,169 | 0 | 100.00% |