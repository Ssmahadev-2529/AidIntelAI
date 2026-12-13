# Dataset Profile: Activity.csv

Generated: 2026-12-11T17:40:55

## 1. File & Format Metadata
- **File Path**: `D:\Myprojects\BDA495\Activity.csv`
- **File Size**: 77,130,294 bytes (73.56 MB / 0.0718 GB)
- **File Format**: CSV (RFC 4180 quoted, multi-value fields serialized with ',' and '\,')
- **Encoding**: UTF-8 (`utf8_valid_4mb_head=True`, `has_utf8_bom=False`)
- **Delimiter / Quoting**: `,` (comma), quote=`"`, escape=`"`
- **Line Endings**: LF (`\n`): True, CRLF (`\r\n`): False
- **Total Rows (PySpark multiLine=true)**: 8,303
- **Total Columns**: 305
- **Corrupt CSV Records**: 0

## 2. Important Column Mapping (Phase 2)

- **Activity identifier**: `iati_identifier`, `other_identifier_ref`
- **Activity title**: `title_narrative`, `title_narrative_xml_lang`
- **Reporting organization**: `reporting_org_ref`, `reporting_org_type`, `reporting_org_narrative`, `reporting_org_secondary_reporter`
- **Recipient country / region**: `recipient_country_code`, `recipient_country_percentage`, `recipient_country_narrative`, `recipient_region_code`, `recipient_region_percentage`, `recipient_region_narrative`, `activity_scope_code`
- **Sector**: `sector_vocabulary`, `sector_code`, `sector_percentage`, `sector_narrative`
- **Activity status**: `activity_status_code`
- **Start date / End date (encoded via activity_date_type + iso_date)**: `activity_date_type`, `activity_date_iso_date`, `activity_date_narrative`
- **Currency / Humanitarian / Hierarchy / Budget Flag**: `default_currency`, `humanitarian`, `hierarchy`, `budget_not_provided`, `last_updated_datetime`
- **Embedded financial columns (Activity-level serialized arrays)**: `budget_type`, `budget_status`, `budget_period_start_iso_date`, `budget_period_end_iso_date`, `budget_value`, `budget_value_currency`, `transaction_transaction_type_code`, `transaction_transaction_date_iso_date`, `transaction_value`, `transaction_value_currency`

## 3. Data Quality Summary
- **Exact Full-Row Duplicates (SHA-256 over all columns)**:
  - Duplicate groups: 3
  - Extra duplicate rows: 3
  - Total rows involved in duplicate groups: 6

## 4. Domain-Specific Validation & Distributions
```json
{
  "id_stats": {
    "null_ids": 0,
    "distinct_ids": 8215,
    "has_embedded_budget": 4771,
    "has_embedded_tx": 8303,
    "multi_country_rows": 661,
    "multi_sector_rows": 2563
  },
  "duplicate_iati_identifier_count": 66,
  "duplicate_iati_identifier_top10": [
    {
      "id": "CH-4-2011005071",
      "count": 4
    },
    {
      "id": "CH-4-2014005276",
      "count": 4
    },
    {
      "id": "CH-4-2012006544",
      "count": 4
    },
    {
      "id": "CH-4-2008004751",
      "count": 4
    },
    {
      "id": "CH-4-2014005274",
      "count": 4
    },
    {
      "id": "CH-4-2014005275",
      "count": 4
    },
    {
      "id": "CH-4-2014005277",
      "count": 4
    },
    {
      "id": "CH-4-2008004752",
      "count": 4
    },
    {
      "id": "CH-4-2011005058",
      "count": 3
    },
    {
      "id": "CH-4-1993000599",
      "count": 3
    }
  ],
  "activity_status_distribution": [
    {
      "code": "2",
      "count": 2692
    },
    {
      "code": "3",
      "count": 2316
    },
    {
      "code": "4",
      "count": 2270
    },
    {
      "code": "1",
      "count": 1018
    },
    {
      "code": "5",
      "count": 6
    },
    {
      "code": "6",
      "count": 1
    }
  ],
  "default_currency_distribution": [
    {
      "currency": "USD",
      "count": 5295
    },
    {
      "currency": "EUR",
      "count": 1320
    },
    {
      "currency": "GBP",
      "count": 797
    },
    {
      "currency": "CHF",
      "count": 325
    },
    {
      "currency": "DKK",
      "count": 158
    },
    {
      "currency": "<NULL>",
      "count": 133
    },
    {
      "currency": "AUD",
      "count": 108
    },
    {
      "currency": "CAD",
      "count": 66
    },
    {
      "currency": "NOK",
      "count": 65
    },
    {
      "currency": "INR",
      "count": 33
    },
    {
      "currency": "SEK",
      "count": 2
    },
    {
      "currency": "KRW",
      "count": 1
    }
  ],
  "top_reporting_orgs": [
    {
      "org_ref": "US-EIN-300108263",
      "org_name": "GlobalGiving",
      "count": 1859
    },
    {
      "org_ref": "DAC-1601",
      "org_name": "Gates Foundation",
      "count": 1309
    },
    {
      "org_ref": "XM-DAC-41122",
      "org_name": "UNICEF",
      "count": 1066
    },
    {
      "org_ref": "XM-DAC-46004",
      "org_name": "Asian Development Bank",
      "count": 395
    },
    {
      "org_ref": "XM-DAC-21-1",
      "org_name": "DFAT / Irish Aid",
      "count": 334
    },
    {
      "org_ref": "GB-GOV-13",
      "org_name": "DEPARTMENT FOR BUSINESS\\, ENERGY & INDUSTRIAL STRATEGY",
      "count": 332
    },
    {
      "org_ref": "CH-4",
      "org_name": "Swiss Agency for Development and Cooperation (SDC)",
      "count": 322
    },
    {
      "org_ref": "FI-3",
      "org_name": "Ministry for Foreign Affairs of Finland",
      "count": 307
    },
    {
      "org_ref": "44000",
      "org_name": "World Bank",
      "count": 242
    },
    {
      "org_ref": "GB-GOV-1",
      "org_name": "UK - Foreign\\, Commonwealth Development Office (FCDO)",
      "count": 231
    },
    {
      "org_ref": "DE-1",
      "org_name": "Bundesministerium f\u00fcr wirtschaftliche Zusammenarbeit und Entwicklung (BMZ),Federal Ministry for Economic Cooperation and Development (BMZ)",
      "count": 143
    },
    {
      "org_ref": "XM-DAC-301-2",
      "org_name": "International Development Research Centre,Centre de recherches pour le d\u00e9veloppement international,Centro Internacional de Investigaciones para el Desarrollo",
      "count": 128
    },
    {
      "org_ref": "NL-KVK-27378529",
      "org_name": "Netherlands Enterprise Agency",
      "count": 122
    },
    {
      "org_ref": "AU-5",
      "org_name": "Australian Aid",
      "count": 108
    },
    {
      "org_ref": "XI-IATI-WBTF",
      "org_name": "World Bank Trust Funds",
      "count": 106
    }
  ],
  "top_recipient_countries": [
    {
      "country_code": "IN",
      "count": 7642
    },
    {
      "country_code": "KE,NG,IN",
      "count": 19
    },
    {
      "country_code": "CO,CR,EG,KE,SN,CI,EC,PH,TR,ZA,IN,RS,VN,BD,JO,MU,MZ,UZ,LK,ID",
      "count": 11
    },
    {
      "country_code": "DZ,EG,LY,MA,TN,BI,KM,DJ,ER,ET,KE,MG,MW,MU,MZ,RW,SO,SS,SD,TZ,UG,ZM,ZW,AO,CM,CF,TD,CG,CD,GA,GQ,ST,BW,SZ,LS,NA,ZA,BJ,BF,CV,CI,GM,GH,GN,GW,LR,ML,MR,NE,NG,SH,SN,SL,TG,CU,DM,DO,GD,HT,JM,MS,LC,VC,CR,SV,GT,HN,BZ,MX,NI,PA,AR,BO,BR,CO,EC,GY,PY,PE,SR,VE,KH,CN,KP,ID,LA,MY,MN,PH,TH,TL,VN,IR,IQ,JO,LB,SY,PS,YE,AM,AZ,GE,KZ,KG,TJ,TM,UZ,AF,BD,BT,IN,MV,MM,NP,PK,LK,AL,BY,BA,XK,MD,ME,MK,RS,TR,UA,FJ,PG,SB,VU,KI,MH,FM,NR,NU,WS,TK,TO,TV,WF",
      "count": 11
    },
    {
      "country_code": "IN,NP",
      "count": 10
    },
    {
      "country_code": "KE,IN",
      "count": 9
    },
    {
      "country_code": "IN,BD",
      "count": 9
    },
    {
      "country_code": "ET,IN",
      "count": 9
    },
    {
      "country_code": "ET,NG,IN",
      "count": 7
    },
    {
      "country_code": "IN,CN",
      "count": 6
    },
    {
      "country_code": "ET,KE,NG,IN",
      "count": 6
    },
    {
      "country_code": "CR,SN,KH,MG,TN,VU,EC,IN,PG,PH,VN,BD,MZ",
      "count": 5
    },
    {
      "country_code": "NG,IN",
      "count": 5
    },
    {
      "country_code": "ET,KE,NG,TZ,UG,IN,PK,BD,ID",
      "count": 5
    },
    {
      "country_code": "UG,IN",
      "count": 5
    },
    {
      "country_code": "IN,PK",
      "count": 5
    },
    {
      "country_code": "ZA,IN,CN",
      "count": 4
    },
    {
      "country_code": "IN,NP,BD",
      "count": 4
    },
    {
      "country_code": "ET,KE,IN",
      "count": 4
    },
    {
      "country_code": "LK,IN",
      "count": 3
    }
  ],
  "date_array_check": {
    "mismatched_date_array_len": 0
  }
}
```

## 5. Sample Records (Key Columns, Truncated to 120 Chars)
```json
[
  {
    "iati_identifier": "44000-P071160",
    "other_identifier_ref": null,
    "title_narrative": "IN: Karnataka Health System Dev",
    "title_narrative_xml_lang": null,
    "reporting_org_ref": "44000",
    "reporting_org_type": "40",
    "reporting_org_narrative": "World Bank",
    "reporting_org_secondary_reporter": null,
    "recipient_country_code": "IN",
    "recipient_country_percentage": "100.0",
    "recipient_country_narrative": "INDIA",
    "recipient_region_code": null,
    "recipient_region_percentage": null,
    "recipient_region_narrative": null,
    "activity_scope_code": null,
    "sector_vocabulary": "1,1,1,1,1,99,99,99,99,98,98,98,98,98,98,98,98,98,98",
    "sector_code": "12110,12250,12263,13020,16011,FD,HG,SA,BH,000062,000522,000637,000023,000623,000063,000635,000522,000063,000062",
    "sector_percentage": "37.0,17.0,17.0,17.0,11.0,7.0,72.0,10.0,11.0,17.0,16.0,17.0,10.0,17.0,67.0,17.0,16.0,67.0,17.0",
    "sector_narrative": "FY17 - Insurance and Pension,FY17 - Health,FY17 - Social Protection,FY17 - Sub-National Government,Disease Control,So...",
    "activity_status_code": "3",
    "activity_date_type": "1,2,3,4",
    "activity_date_iso_date": "2002-09-13T00:00:00Z,2006-08-22T00:00:00Z,2017-03-31T00:00:00Z,2017-03-31T00:00:00Z",
    "activity_date_narrative": "Planned start date of the activity,Actual start date of the activity,Planned end date of the activity,Actual end date...",
    "default_currency": "USD",
    "humanitarian": null,
    "hierarchy": "1",
    "budget_not_provided": null,
    "last_updated_datetime": "2026-11-20T11:35:17Z",
    "budget_type": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_status": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_period_start_iso_date": "2006-08-01T00:00:00Z,2006-09-01T00:00:00Z,2006-10-01T00:00:00Z,2006-11-01T00:00:00Z,2006-12-01T00:00:00Z,2007-01-01T0...",
    "budget_period_end_iso_date": "2006-08-31T00:00:00Z,2006-09-30T00:00:00Z,2006-10-31T00:00:00Z,2006-11-30T00:00:00Z,2006-12-31T00:00:00Z,2007-01-31T0...",
    "budget_value": "0.0,0.0,0.0,0.0,0.0,489913.64,489913.64,489913.65,734870.47,734870.47,734870.47,800000.0,800000.0,800000.0,1469740.93...",
    "budget_value_currency": "USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,U...",
    "transaction_transaction_type_code": "2,2,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3...",
    "transaction_transaction_date_iso_date": "2006-08-31T00:00:00Z,2012-09-30T00:00:00Z,2016-10-31T00:00:00Z,2017-08-31T00:00:00Z,2007-08-31T00:00:00Z,2008-02-29T0...",
    "transaction_value": "1.4183E8,7.0E7,-193369.0,-263871.0,2.5E7,873408.0,665837.0,19133.0,1568016.0,1.2286988E7,1548479.0,1.4159189E7,870336...",
    "transaction_value_currency": null
  },
  {
    "iati_identifier": "44000-P071250",
    "other_identifier_ref": null,
    "title_narrative": "IN:AP and Telangana Municipal Devlpmnt",
    "title_narrative_xml_lang": null,
    "reporting_org_ref": "44000",
    "reporting_org_type": "40",
    "reporting_org_narrative": "World Bank",
    "reporting_org_secondary_reporter": null,
    "recipient_country_code": "IN",
    "recipient_country_percentage": "100.0",
    "recipient_country_narrative": "INDIA",
    "recipient_region_code": null,
    "recipient_region_percentage": null,
    "recipient_region_narrative": null,
    "activity_scope_code": null,
    "sector_vocabulary": "1,99,99,99,99,98,98,98,98,98,98,98,98,98,98,98,98,98,98",
    "sector_code": "43032,SA,WZ,TC,BH,000712,000071,000334,000334,000711,000043,000033,000437,000431,000023,000714,000431,000712,000715",
    "sector_percentage": "100.0,10.0,40.0,10.0,40.0,45.0,95.0,1.0,1.0,46.0,4.0,1.0,3.0,1.0,10.0,1.0,1.0,45.0,3.0",
    "sector_narrative": "FY17 - Social Protection,FY17 - Other Water Supply\\, Sanitation and Waste Management,FY17 - Urban Transport,FY17 - Su...",
    "activity_status_code": "3",
    "activity_date_type": "1,2,3,4",
    "activity_date_iso_date": "2001-11-22T00:00:00Z,2009-12-10T00:00:00Z,2018-12-31T00:00:00Z,2018-12-31T00:00:00Z",
    "activity_date_narrative": "Planned start date of the activity,Actual start date of the activity,Planned end date of the activity,Actual end date...",
    "default_currency": "USD",
    "humanitarian": null,
    "hierarchy": "1",
    "budget_not_provided": null,
    "last_updated_datetime": "2026-11-20T11:35:17Z",
    "budget_type": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_status": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_period_start_iso_date": "2009-12-01T00:00:00Z,2010-01-01T00:00:00Z,2010-02-01T00:00:00Z,2010-03-01T00:00:00Z,2010-04-01T00:00:00Z,2010-05-01T0...",
    "budget_period_end_iso_date": "2009-12-31T00:00:00Z,2010-01-31T00:00:00Z,2010-02-28T00:00:00Z,2010-03-31T00:00:00Z,2010-04-30T00:00:00Z,2010-05-31T0...",
    "budget_value": "0.0,666666.67,666666.67,666666.66,666666.67,666666.67,666666.66,666666.67,666666.67,666666.66,1666666.67,1666666.67,1...",
    "budget_value_currency": "USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,U...",
    "transaction_transaction_type_code": "2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3...",
    "transaction_transaction_date_iso_date": "2009-12-31T00:00:00Z,2019-08-31T00:00:00Z,2010-03-31T00:00:00Z,2010-09-30T00:00:00Z,2011-05-31T00:00:00Z,2011-06-30T0...",
    "transaction_value": "3.0E8,-9.3642402E7,2.075E7,176778.0,1175582.0,125263.0,587102.0,263280.0,191289.0,249225.0,242647.0,207891.0,328108.0...",
    "transaction_value_currency": null
  },
  {
    "iati_identifier": "44000-P073370",
    "other_identifier_ref": null,
    "title_narrative": "IN: Madhya Pradesh Water Sector Restruct",
    "title_narrative_xml_lang": null,
    "reporting_org_ref": "44000",
    "reporting_org_type": "40",
    "reporting_org_narrative": "World Bank",
    "reporting_org_secondary_reporter": null,
    "recipient_country_code": "IN",
    "recipient_country_percentage": "100.0",
    "recipient_country_narrative": "INDIA",
    "recipient_region_code": null,
    "recipient_region_percentage": null,
    "recipient_region_narrative": null,
    "activity_scope_code": null,
    "sector_vocabulary": "1,1,1,1,1,1,99,99,99,99,99,98,98,98,98,98,98,98,98,98,98",
    "sector_code": "15129,31130,31140,31163,31166,31182,BH,AL,AB,AF,AI,000072,000332,000085,000721,000721,000023,000723,000043,000723,000723",
    "sector_percentage": "11.0,40.0,40.0,2.0,3.0,3.0,11.0,1.0,7.0,1.0,80.0,43.0,15.0,29.0,15.0,15.0,10.0,28.0,14.0,28.0,28.0",
    "sector_narrative": "FY17 - Sub-National Government,FY17 - Livestock,FY17 - Agricultural Extension\\, Research\\, and Other Support Activiti...",
    "activity_status_code": "3",
    "activity_date_type": "1,2,3,4",
    "activity_date_iso_date": "2002-06-11T00:00:00Z,2004-09-07T00:00:00Z,2015-06-30T00:00:00Z,2015-06-30T00:00:00Z",
    "activity_date_narrative": "Planned start date of the activity,Actual start date of the activity,Planned end date of the activity,Actual end date...",
    "default_currency": "USD",
    "humanitarian": null,
    "hierarchy": "1",
    "budget_not_provided": null,
    "last_updated_datetime": "2026-11-20T11:35:17Z",
    "budget_type": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_status": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_period_start_iso_date": "2004-09-01T00:00:00Z,2004-10-01T00:00:00Z,2004-11-01T00:00:00Z,2004-12-01T00:00:00Z,2005-01-01T00:00:00Z,2005-02-01T0...",
    "budget_period_end_iso_date": "2004-09-30T00:00:00Z,2004-10-31T00:00:00Z,2004-11-30T00:00:00Z,2004-12-31T00:00:00Z,2005-01-31T00:00:00Z,2005-02-28T0...",
    "budget_value": "0.0,0.0,0.0,0.0,1666666.67,1666666.67,1666666.66,3333333.33,3333333.33,3333333.34,2266666.67,2266666.67,2266666.66,22...",
    "budget_value_currency": "USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,U...",
    "transaction_transaction_type_code": "2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3...",
    "transaction_transaction_date_iso_date": "2004-09-30T00:00:00Z,2009-11-30T00:00:00Z,2005-01-31T00:00:00Z,2005-06-30T00:00:00Z,2005-11-30T00:00:00Z,2006-10-31T0...",
    "transaction_value": "3.9402E8,-6617713.0,2.19701E7,226172.0,239532.0,2156589.0,903615.0,4065326.0,647756.0,2876738.0,1253036.0,1712998.0,2...",
    "transaction_value_currency": null
  },
  {
    "iati_identifier": "44000-P075058",
    "other_identifier_ref": null,
    "title_narrative": "IN: TN Health Systems",
    "title_narrative_xml_lang": null,
    "reporting_org_ref": "44000",
    "reporting_org_type": "40",
    "reporting_org_narrative": "World Bank",
    "reporting_org_secondary_reporter": null,
    "recipient_country_code": "IN",
    "recipient_country_percentage": "100.0",
    "recipient_country_narrative": "INDIA",
    "recipient_region_code": null,
    "recipient_region_percentage": null,
    "recipient_region_narrative": null,
    "activity_scope_code": null,
    "sector_vocabulary": "1,1,1,1,1,99,99,99,98,98,98,98,98,98,98,98,98,98",
    "sector_code": "12110,12191,12220,12230,13020,BH,HG,SA,000635,000637,000625,000063,000062,000023,000062,000063,000063,000637",
    "sector_percentage": "41.0,5.0,17.0,20.0,17.0,19.0,80.0,1.0,17.0,17.0,17.0,67.0,17.0,10.0,17.0,67.0,67.0,17.0",
    "sector_narrative": "FY17 - Sub-National Government,FY17 - Health,FY17 - Social Protection,Reproductive and Maternal Health,Child Health,N...",
    "activity_status_code": "3",
    "activity_date_type": "1,2,3,4",
    "activity_date_iso_date": "2003-11-18T00:00:00Z,2004-12-16T00:00:00Z,2015-09-15T00:00:00Z,2015-09-15T00:00:00Z",
    "activity_date_narrative": "Planned start date of the activity,Actual start date of the activity,Planned end date of the activity,Actual end date...",
    "default_currency": "USD",
    "humanitarian": null,
    "hierarchy": "1",
    "budget_not_provided": null,
    "last_updated_datetime": "2026-11-20T11:35:17Z",
    "budget_type": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_status": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_period_start_iso_date": "2004-12-01T00:00:00Z,2005-01-01T00:00:00Z,2005-02-01T00:00:00Z,2005-03-01T00:00:00Z,2005-04-01T00:00:00Z,2005-05-01T0...",
    "budget_period_end_iso_date": "2004-12-31T00:00:00Z,2005-01-31T00:00:00Z,2005-02-28T00:00:00Z,2005-03-31T00:00:00Z,2005-04-30T00:00:00Z,2005-05-31T0...",
    "budget_value": "70000.0,70000.0,70000.0,70000.0,70000.0,70000.0,70000.0,734197.92,734197.92,734197.92,734197.92,734197.92,734197.92,7...",
    "budget_value_currency": "USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,U...",
    "transaction_transaction_type_code": "2,2,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,5...",
    "transaction_transaction_date_iso_date": "2004-12-31T00:00:00Z,2005-06-30T00:00:00Z,2010-04-30T00:00:00Z,2016-04-30T00:00:00Z,2005-03-31T00:00:00Z,2005-08-31T0...",
    "transaction_value": "1.1083E8,-2.0056362E7,1.177E8,-681684.0,7500000.0,15943.0,43230.0,127518.0,20004.0,4186986.0,1006141.0,4036994.0,2048...",
    "transaction_value_currency": null
  },
  {
    "iati_identifier": "44000-P079675",
    "other_identifier_ref": null,
    "title_narrative": "IN: Karn Municipal Reform",
    "title_narrative_xml_lang": null,
    "reporting_org_ref": "44000",
    "reporting_org_type": "40",
    "reporting_org_narrative": "World Bank",
    "reporting_org_secondary_reporter": null,
    "recipient_country_code": "IN",
    "recipient_country_percentage": "100.0",
    "recipient_country_narrative": "INDIA",
    "recipient_region_code": null,
    "recipient_region_percentage": null,
    "recipient_region_narrative": null,
    "activity_scope_code": null,
    "sector_vocabulary": "1,1,1,1,1,99,99,99,99,98,98,98,98,98,98,98,98,98,98,98,98",
    "sector_code": "14020,14030,15126,15129,21023,BC,WZ,TC,BH,000437,000715,000431,000431,000072,000043,000715,000043,000072,000711,00072...",
    "sector_percentage": "27.0,27.0,5.0,11.0,30.0,5.0,54.0,30.0,11.0,18.0,13.0,8.0,8.0,13.0,26.0,13.0,26.0,13.0,24.0,13.0,25.0",
    "sector_narrative": "FY17 - Central Government (Central Agencies),FY17 - Other Water Supply\\, Sanitation and Waste Management,FY17 - Urban...",
    "activity_status_code": "3",
    "activity_date_type": "1,2,3,4",
    "activity_date_iso_date": "2003-06-13T00:00:00Z,2006-03-14T00:00:00Z,2015-03-31T00:00:00Z,2015-03-31T00:00:00Z",
    "activity_date_narrative": "Planned start date of the activity,Actual start date of the activity,Planned end date of the activity,Actual end date...",
    "default_currency": "USD",
    "humanitarian": null,
    "hierarchy": "1",
    "budget_not_provided": null,
    "last_updated_datetime": "2026-11-20T11:35:17Z",
    "budget_type": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_status": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1...",
    "budget_period_start_iso_date": "2006-03-01T00:00:00Z,2006-04-01T00:00:00Z,2006-05-01T00:00:00Z,2006-06-01T00:00:00Z,2006-07-01T00:00:00Z,2006-08-01T0...",
    "budget_period_end_iso_date": "2006-03-31T00:00:00Z,2006-04-30T00:00:00Z,2006-05-31T00:00:00Z,2006-06-30T00:00:00Z,2006-07-31T00:00:00Z,2006-08-31T0...",
    "budget_value": "0.0,0.0,0.0,0.0,1770000.0,1770000.0,1760000.0,1730000.0,1730000.0,1740000.0,1800000.0,1800000.0,1800000.0,3030000.0,3...",
    "budget_value_currency": "USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,USD,U...",
    "transaction_transaction_type_code": "2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3...",
    "transaction_transaction_date_iso_date": "2006-03-31T00:00:00Z,2015-10-31T00:00:00Z,2006-07-31T00:00:00Z,2006-08-31T00:00:00Z,2006-10-31T00:00:00Z,2007-02-28T0...",
    "transaction_value": "2.16E8,-1.1385631E7,540000.0,1.0E7,456853.0,5645349.0,1102125.0,3220144.0,3344183.0,4636905.0,6906364.0,3574651.0,104...",
    "transaction_value_currency": null
  }
]
```

## 6. Complete Schema, Inferred PySpark Types, and Missing Value Profile

| # | Column Name | Raw CSV Type | Spark Inferred Type (Sample) | Missing Count | Non-Missing Count | Missing % |
|---:|---|---|---|---:|---:|---:|
| 1 | `dataset_version` | string | `double` | 0 | 8,303 | 0.00% |
| 2 | `dataset_generated_datetime` | string | `timestamp` | 50 | 8,253 | 0.60% |
| 3 | `dataset_linked_data_default` | string | `string` | 8,021 | 282 | 96.60% |
| 4 | `last_updated_datetime` | string | `timestamp` | 645 | 7,658 | 7.77% |
| 5 | `xml_lang` | string | `string` | 233 | 8,070 | 2.81% |
| 6 | `default_currency` | string | `string` | 133 | 8,170 | 1.60% |
| 7 | `humanitarian` | string | `boolean` | 5,263 | 3,040 | 63.39% |
| 8 | `hierarchy` | string | `int` | 3,441 | 4,862 | 41.44% |
| 9 | `linked_data_uri` | string | `string` | 8,253 | 50 | 99.40% |
| 10 | `budget_not_provided` | string | `int` | 8,294 | 9 | 99.89% |
| 11 | `iati_identifier` | string | `string` | 0 | 8,303 | 0.00% |
| 12 | `reporting_org_ref` | string | `string` | 0 | 8,303 | 0.00% |
| 13 | `reporting_org_type` | string | `int` | 0 | 8,303 | 0.00% |
| 14 | `reporting_org_secondary_reporter` | string | `boolean` | 5,084 | 3,219 | 61.23% |
| 15 | `reporting_org_narrative` | string | `string` | 0 | 8,303 | 0.00% |
| 16 | `reporting_org_narrative_xml_lang` | string | `string` | 5,990 | 2,313 | 72.14% |
| 17 | `title_narrative` | string | `string` | 0 | 8,303 | 0.00% |
| 18 | `title_narrative_xml_lang` | string | `string` | 6,395 | 1,908 | 77.02% |
| 19 | `description_type` | string | `string` | 2,965 | 5,338 | 35.71% |
| 20 | `description_narrative` | string | `string` | 268 | 8,035 | 3.23% |
| 21 | `description_narrative_xml_lang` | string | `string` | 4,503 | 3,800 | 54.23% |
| 22 | `participating_org_ref` | string | `string` | 130 | 8,173 | 1.57% |
| 23 | `participating_org_type` | string | `string` | 6 | 8,297 | 0.07% |
| 24 | `participating_org_role` | string | `string` | 0 | 8,303 | 0.00% |
| 25 | `participating_org_activity_id` | string | `string` | 6,437 | 1,866 | 77.53% |
| 26 | `participating_org_crs_channel_code` | string | `string` | 6,229 | 2,074 | 75.02% |
| 27 | `participating_org_narrative` | string | `string` | 1,879 | 6,424 | 22.63% |
| 28 | `participating_org_narrative_xml_lang` | string | `string` | 6,118 | 2,185 | 73.68% |
| 29 | `other_identifier_ref` | string | `string` | 3,534 | 4,769 | 42.56% |
| 30 | `other_identifier_type` | string | `string` | 3,534 | 4,769 | 42.56% |
| 31 | `other_identifier_owner_org_ref` | string | `string` | 5,802 | 2,501 | 69.88% |
| 32 | `other_identifier_owner_org_narrative` | string | `string` | 6,247 | 2,056 | 75.24% |
| 33 | `other_identifier_owner_org_narrative_xml_lang` | string | `string` | 7,049 | 1,254 | 84.90% |
| 34 | `activity_status_code` | string | `int` | 0 | 8,303 | 0.00% |
| 35 | `activity_date_type` | string | `string` | 0 | 8,303 | 0.00% |
| 36 | `activity_date_iso_date` | string | `string` | 0 | 8,303 | 0.00% |
| 37 | `activity_date_narrative` | string | `string` | 6,021 | 2,282 | 72.52% |
| 38 | `activity_date_narrative_xml_lang` | string | `string` | 7,073 | 1,230 | 85.19% |
| 39 | `contact_info_type` | string | `string` | 2,889 | 5,414 | 34.79% |
| 40 | `contact_info_organisation_narrative` | string | `string` | 2,261 | 6,042 | 27.23% |
| 41 | `contact_info_organisation_narrative_xml_lang` | string | `string` | 6,959 | 1,344 | 83.81% |
| 42 | `contact_info_department_narrative` | string | `string` | 7,153 | 1,150 | 86.15% |
| 43 | `contact_info_department_narrative_xml_lang` | string | `string` | 7,118 | 1,185 | 85.73% |
| 44 | `contact_info_person_name_narrative` | string | `string` | 7,413 | 890 | 89.28% |
| 45 | `contact_info_person_name_narrative_xml_lang` | string | `string` | 7,221 | 1,082 | 86.97% |
| 46 | `contact_info_job_title_narrative` | string | `string` | 8,081 | 222 | 97.33% |
| 47 | `contact_info_job_title_narrative_xml_lang` | string | `string` | 7,218 | 1,085 | 86.93% |
| 48 | `contact_info_telephone` | string | `string` | 5,462 | 2,841 | 65.78% |
| 49 | `contact_info_email` | string | `string` | 3,331 | 4,972 | 40.12% |
| 50 | `contact_info_website` | string | `string` | 4,650 | 3,653 | 56.00% |
| 51 | `contact_info_mailing_address_narrative` | string | `string` | 1,678 | 6,625 | 20.21% |
| 52 | `contact_info_mailing_address_narrative_xml_lang` | string | `string` | 6,819 | 1,484 | 82.13% |
| 53 | `activity_scope_code` | string | `int` | 4,073 | 4,230 | 49.05% |
| 54 | `recipient_country_code` | string | `string` | 0 | 8,303 | 0.00% |
| 55 | `recipient_country_percentage` | string | `string` | 3,356 | 4,947 | 40.42% |
| 56 | `recipient_country_narrative` | string | `string` | 5,450 | 2,853 | 65.64% |
| 57 | `recipient_country_narrative_xml_lang` | string | `string` | 6,717 | 1,586 | 80.90% |
| 58 | `recipient_region_code` | string | `string` | 6,915 | 1,388 | 83.28% |
| 59 | `recipient_region_vocabulary` | string | `string` | 6,952 | 1,351 | 83.73% |
| 60 | `recipient_region_vocabulary_uri` | string | `string` | 8,303 | 0 | 100.00% |
| 61 | `recipient_region_percentage` | string | `string` | 6,922 | 1,381 | 83.37% |
| 62 | `recipient_region_narrative` | string | `string` | 7,211 | 1,092 | 86.85% |
| 63 | `recipient_region_narrative_xml_lang` | string | `string` | 7,232 | 1,071 | 87.10% |
| 64 | `location_ref` | string | `string` | 7,923 | 380 | 95.42% |
| 65 | `location_location_reach_code` | string | `string` | 4,797 | 3,506 | 57.77% |
| 66 | `location_location_id_code` | string | `string` | 7,284 | 1,019 | 87.73% |
| 67 | `location_location_id_vocabulary` | string | `string` | 6,286 | 2,017 | 75.71% |
| 68 | `location_name_narrative` | string | `string` | 4,737 | 3,566 | 57.05% |
| 69 | `location_name_narrative_xml_lang` | string | `string` | 7,097 | 1,206 | 85.48% |
| 70 | `location_description_narrative` | string | `string` | 5,548 | 2,755 | 66.82% |
| 71 | `location_description_narrative_xml_lang` | string | `string` | 7,201 | 1,102 | 86.73% |
| 72 | `location_activity_description_narrative` | string | `string` | 8,155 | 148 | 98.22% |
| 73 | `location_activity_description_narrative_xml_lang` | string | `string` | 7,234 | 1,069 | 87.13% |
| 74 | `location_administrative_code` | string | `string` | 8,022 | 281 | 96.62% |
| 75 | `location_administrative_vocabulary` | string | `string` | 7,024 | 1,279 | 84.60% |
| 76 | `location_administrative_level` | string | `string` | 7,040 | 1,263 | 84.79% |
| 77 | `location_point_srsName` | string | `string` | 5,881 | 2,422 | 70.83% |
| 78 | `location_point_pos` | string | `string` | 5,916 | 2,387 | 71.25% |
| 79 | `location_exactness_code` | string | `string` | 4,874 | 3,429 | 58.70% |
| 80 | `location_location_class_code` | string | `string` | 6,670 | 1,633 | 80.33% |
| 81 | `location_feature_designation_code` | string | `string` | 6,932 | 1,371 | 83.49% |
| 82 | `sector_vocabulary` | string | `string` | 665 | 7,638 | 8.01% |
| 83 | `sector_vocabulary_uri` | string | `string` | 6,508 | 1,795 | 78.38% |
| 84 | `sector_code` | string | `string` | 348 | 7,955 | 4.19% |
| 85 | `sector_percentage` | string | `string` | 3,216 | 5,087 | 38.73% |
| 86 | `sector_narrative` | string | `string` | 5,850 | 2,453 | 70.46% |
| 87 | `sector_narrative_xml_lang` | string | `string` | 7,090 | 1,213 | 85.39% |
| 88 | `tag_code` | string | `string` | 6,247 | 2,056 | 75.24% |
| 89 | `tag_vocabulary` | string | `string` | 6,247 | 2,056 | 75.24% |
| 90 | `tag_vocabulary_uri` | string | `string` | 7,928 | 375 | 95.48% |
| 91 | `tag_narrative` | string | `string` | 7,761 | 542 | 93.47% |
| 92 | `tag_narrative_xml_lang` | string | `string` | 7,940 | 363 | 95.63% |
| 93 | `country_budget_items_vocabulary` | string | `int` | 6,860 | 1,443 | 82.62% |
| 94 | `country_budget_items_budget_item_code` | string | `string` | 6,860 | 1,443 | 82.62% |
| 95 | `country_budget_items_budget_item_percentage` | string | `string` | 6,860 | 1,443 | 82.62% |
| 96 | `country_budget_items_budget_item_description_narrative` | string | `string` | 6,860 | 1,443 | 82.62% |
| 97 | `country_budget_items_budget_item_description_narrative_xml_lang` | string | `string` | 7,206 | 1,097 | 86.79% |
| 98 | `humanitarian_scope_type` | string | `string` | 8,248 | 55 | 99.34% |
| 99 | `humanitarian_scope_vocabulary` | string | `string` | 8,248 | 55 | 99.34% |
| 100 | `humanitarian_scope_vocabulary_uri` | string | `string` | 8,283 | 20 | 99.76% |
| 101 | `humanitarian_scope_code` | string | `string` | 8,256 | 47 | 99.43% |
| 102 | `humanitarian_scope_narrative` | string | `string` | 8,288 | 15 | 99.82% |
| 103 | `humanitarian_scope_narrative_xml_lang` | string | `string` | 8,295 | 8 | 99.90% |
| 104 | `policy_marker_vocabulary` | string | `string` | 3,854 | 4,449 | 46.42% |
| 105 | `policy_marker_vocabulary_uri` | string | `string` | 7,872 | 431 | 94.81% |
| 106 | `policy_marker_code` | string | `string` | 3,425 | 4,878 | 41.25% |
| 107 | `policy_marker_significance` | string | `string` | 3,908 | 4,395 | 47.07% |
| 108 | `policy_marker_narrative` | string | `string` | 6,945 | 1,358 | 83.64% |
| 109 | `policy_marker_narrative_xml_lang` | string | `string` | 7,145 | 1,158 | 86.05% |
| 110 | `collaboration_type_code` | string | `int` | 437 | 7,866 | 5.26% |
| 111 | `default_flow_type_code` | string | `int` | 719 | 7,584 | 8.66% |
| 112 | `default_finance_type_code` | string | `int` | 2,522 | 5,781 | 30.37% |
| 113 | `default_aid_type_code` | string | `string` | 587 | 7,716 | 7.07% |
| 114 | `default_aid_type_vocabulary` | string | `string` | 5,739 | 2,564 | 69.12% |
| 115 | `default_tied_status_code` | string | `int` | 2,541 | 5,762 | 30.60% |
| 116 | `budget_type` | string | `string` | 3,674 | 4,629 | 44.25% |
| 117 | `budget_status` | string | `string` | 4,040 | 4,263 | 48.66% |
| 118 | `budget_period_start_iso_date` | string | `string` | 3,532 | 4,771 | 42.54% |
| 119 | `budget_period_end_iso_date` | string | `string` | 3,532 | 4,771 | 42.54% |
| 120 | `budget_value` | string | `string` | 3,532 | 4,771 | 42.54% |
| 121 | `budget_value_currency` | string | `string` | 4,008 | 4,295 | 48.27% |
| 122 | `budget_value_value_date` | string | `string` | 3,532 | 4,771 | 42.54% |
| 123 | `planned_disbursement_type` | string | `string` | 6,376 | 1,927 | 76.79% |
| 124 | `planned_disbursement_period_start_iso_date` | string | `string` | 6,291 | 2,012 | 75.77% |
| 125 | `planned_disbursement_period_end_iso_date` | string | `string` | 6,291 | 2,012 | 75.77% |
| 126 | `planned_disbursement_value` | string | `string` | 6,291 | 2,012 | 75.77% |
| 127 | `planned_disbursement_value_currency` | string | `string` | 6,411 | 1,892 | 77.21% |
| 128 | `planned_disbursement_value_value_date` | string | `string` | 6,291 | 2,012 | 75.77% |
| 129 | `planned_disbursement_provider_org_ref` | string | `string` | 6,419 | 1,884 | 77.31% |
| 130 | `planned_disbursement_provider_org_provider_activity_id` | string | `string` | 8,041 | 262 | 96.84% |
| 131 | `planned_disbursement_provider_org_type` | string | `string` | 6,383 | 1,920 | 76.88% |
| 132 | `planned_disbursement_provider_org_narrative` | string | `string` | 7,451 | 852 | 89.74% |
| 133 | `planned_disbursement_provider_org_narrative_xml_lang` | string | `string` | 7,109 | 1,194 | 85.62% |
| 134 | `planned_disbursement_receiver_org_ref` | string | `string` | 7,577 | 726 | 91.26% |
| 135 | `planned_disbursement_receiver_org_receiver_activity_id` | string | `string` | 8,150 | 153 | 98.16% |
| 136 | `planned_disbursement_receiver_org_type` | string | `string` | 7,415 | 888 | 89.31% |
| 137 | `planned_disbursement_receiver_org_narrative` | string | `string` | 7,568 | 735 | 91.15% |
| 138 | `planned_disbursement_receiver_org_narrative_xml_lang` | string | `string` | 7,109 | 1,194 | 85.62% |
| 139 | `capital_spend_percentage` | string | `double` | 4,206 | 4,097 | 50.66% |
| 140 | `transaction_ref` | string | `string` | 4,301 | 4,002 | 51.80% |
| 141 | `transaction_humanitarian` | string | `string` | 7,059 | 1,244 | 85.02% |
| 142 | `transaction_transaction_type_code` | string | `string` | 0 | 8,303 | 0.00% |
| 143 | `transaction_transaction_date_iso_date` | string | `string` | 0 | 8,303 | 0.00% |
| 144 | `transaction_value` | string | `string` | 0 | 8,303 | 0.00% |
| 145 | `transaction_value_currency` | string | `string` | 3,899 | 4,404 | 46.96% |
| 146 | `transaction_value_value_date` | string | `string` | 0 | 8,303 | 0.00% |
| 147 | `transaction_description_narrative` | string | `string` | 5,543 | 2,760 | 66.76% |
| 148 | `transaction_description_narrative_xml_lang` | string | `string` | 6,966 | 1,337 | 83.90% |
| 149 | `transaction_provider_org_ref` | string | `string` | 2,285 | 6,018 | 27.52% |
| 150 | `transaction_provider_org_provider_activity_id` | string | `string` | 6,550 | 1,753 | 78.89% |
| 151 | `transaction_provider_org_type` | string | `string` | 4,891 | 3,412 | 58.91% |
| 152 | `transaction_provider_org_narrative` | string | `string` | 4,000 | 4,303 | 48.18% |
| 153 | `transaction_provider_org_narrative_xml_lang` | string | `string` | 7,027 | 1,276 | 84.63% |
| 154 | `transaction_receiver_org_ref` | string | `string` | 2,734 | 5,569 | 32.93% |
| 155 | `transaction_receiver_org_receiver_activity_id` | string | `string` | 6,833 | 1,470 | 82.30% |
| 156 | `transaction_receiver_org_type` | string | `string` | 4,906 | 3,397 | 59.09% |
| 157 | `transaction_receiver_org_narrative` | string | `string` | 3,511 | 4,792 | 42.29% |
| 158 | `transaction_receiver_org_narrative_xml_lang` | string | `string` | 6,814 | 1,489 | 82.07% |
| 159 | `transaction_disbursement_channel_code` | string | `string` | 3,686 | 4,617 | 44.39% |
| 160 | `transaction_sector_vocabulary` | string | `string` | 8,288 | 15 | 99.82% |
| 161 | `transaction_sector_vocabulary_uri` | string | `string` | 8,303 | 0 | 100.00% |
| 162 | `transaction_sector_code` | string | `string` | 7,953 | 350 | 95.78% |
| 163 | `transaction_sector_narrative` | string | `string` | 8,296 | 7 | 99.92% |
| 164 | `transaction_sector_narrative_xml_lang` | string | `string` | 8,302 | 1 | 99.99% |
| 165 | `transaction_recipient_country_code` | string | `string` | 8,294 | 9 | 99.89% |
| 166 | `transaction_recipient_country_narrative` | string | `string` | 8,294 | 9 | 99.89% |
| 167 | `transaction_recipient_country_narrative_xml_lang` | string | `string` | 8,299 | 4 | 99.95% |
| 168 | `transaction_recipient_region_code` | string | `string` | 8,295 | 8 | 99.90% |
| 169 | `transaction_recipient_region_vocabulary` | string | `string` | 8,303 | 0 | 100.00% |
| 170 | `transaction_recipient_region_vocabulary_uri` | string | `string` | 8,303 | 0 | 100.00% |
| 171 | `transaction_recipient_region_narrative` | string | `string` | 8,295 | 8 | 99.90% |
| 172 | `transaction_recipient_region_narrative_xml_lang` | string | `string` | 8,299 | 4 | 99.95% |
| 173 | `transaction_flow_type_code` | string | `string` | 7,774 | 529 | 93.63% |
| 174 | `transaction_finance_type_code` | string | `string` | 7,704 | 599 | 92.79% |
| 175 | `transaction_aid_type_code` | string | `string` | 7,826 | 477 | 94.26% |
| 176 | `transaction_aid_type_vocabulary` | string | `string` | 8,197 | 106 | 98.72% |
| 177 | `transaction_tied_status_code` | string | `string` | 7,740 | 563 | 93.22% |
| 178 | `document_link_url` | string | `string` | 2,552 | 5,751 | 30.74% |
| 179 | `document_link_format` | string | `string` | 2,552 | 5,751 | 30.74% |
| 180 | `document_link_title_narrative` | string | `string` | 2,552 | 5,751 | 30.74% |
| 181 | `document_link_title_narrative_xml_lang` | string | `string` | 6,799 | 1,504 | 81.89% |
| 182 | `document_link_description_narrative` | string | `string` | 8,158 | 145 | 98.25% |
| 183 | `document_link_description_narrative_xml_lang` | string | `string` | 8,249 | 54 | 99.35% |
| 184 | `document_link_category_code` | string | `string` | 2,552 | 5,751 | 30.74% |
| 185 | `document_link_language_code` | string | `string` | 2,974 | 5,329 | 35.82% |
| 186 | `document_link_document_date_iso_date` | string | `string` | 6,443 | 1,860 | 77.60% |
| 187 | `related_activity_ref` | string | `string` | 5,709 | 2,594 | 68.76% |
| 188 | `related_activity_type` | string | `string` | 5,709 | 2,594 | 68.76% |
| 189 | `legacy_data_name` | string | `string` | 8,278 | 25 | 99.70% |
| 190 | `legacy_data_value` | string | `string` | 8,278 | 25 | 99.70% |
| 191 | `legacy_data_iati_equivalent` | string | `string` | 8,303 | 0 | 100.00% |
| 192 | `conditions_attached` | string | `boolean` | 3,853 | 4,450 | 46.40% |
| 193 | `conditions_condition_type` | string | `string` | 6,374 | 1,929 | 76.77% |
| 194 | `conditions_condition_narrative` | string | `string` | 6,374 | 1,929 | 76.77% |
| 195 | `conditions_condition_narrative_xml_lang` | string | `string` | 6,856 | 1,447 | 82.57% |
| 196 | `result_type` | string | `string` | 6,202 | 2,101 | 74.70% |
| 197 | `result_aggregation_status` | string | `string` | 6,354 | 1,949 | 76.53% |
| 198 | `result_title_narrative` | string | `string` | 6,210 | 2,093 | 74.79% |
| 199 | `result_title_narrative_xml_lang` | string | `string` | 7,096 | 1,207 | 85.46% |
| 200 | `result_description_narrative` | string | `string` | 6,682 | 1,621 | 80.48% |
| 201 | `result_description_narrative_xml_lang` | string | `string` | 7,179 | 1,124 | 86.46% |
| 202 | `result_document_link_url` | string | `string` | 7,984 | 319 | 96.16% |
| 203 | `result_document_link_format` | string | `string` | 7,984 | 319 | 96.16% |
| 204 | `result_document_link_title_narrative` | string | `string` | 7,984 | 319 | 96.16% |
| 205 | `result_document_link_title_narrative_xml_lang` | string | `string` | 8,283 | 20 | 99.76% |
| 206 | `result_document_link_description_narrative` | string | `string` | 8,298 | 5 | 99.94% |
| 207 | `result_document_link_description_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 208 | `result_document_link_category_code` | string | `string` | 7,984 | 319 | 96.16% |
| 209 | `result_document_link_language_code` | string | `string` | 8,009 | 294 | 96.46% |
| 210 | `result_document_link_document_date_iso_date` | string | `string` | 8,003 | 300 | 96.39% |
| 211 | `result_reference_code` | string | `string` | 8,255 | 48 | 99.42% |
| 212 | `result_reference_vocabulary` | string | `string` | 8,255 | 48 | 99.42% |
| 213 | `result_reference_vocabulary_uri` | string | `string` | 8,284 | 19 | 99.77% |
| 214 | `result_indicator_measure` | string | `string` | 6,584 | 1,719 | 79.30% |
| 215 | `result_indicator_ascending` | string | `string` | 6,795 | 1,508 | 81.84% |
| 216 | `result_indicator_aggregation_status` | string | `string` | 8,211 | 92 | 98.89% |
| 217 | `result_indicator_title_narrative` | string | `string` | 6,210 | 2,093 | 74.79% |
| 218 | `result_indicator_title_narrative_xml_lang` | string | `string` | 7,099 | 1,204 | 85.50% |
| 219 | `result_indicator_description_narrative` | string | `string` | 7,696 | 607 | 92.69% |
| 220 | `result_indicator_description_narrative_xml_lang` | string | `string` | 7,159 | 1,144 | 86.22% |
| 221 | `result_indicator_document_link_url` | string | `string` | 8,303 | 0 | 100.00% |
| 222 | `result_indicator_document_link_format` | string | `string` | 8,303 | 0 | 100.00% |
| 223 | `result_indicator_document_link_title_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 224 | `result_indicator_document_link_title_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 225 | `result_indicator_document_link_description_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 226 | `result_indicator_document_link_description_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 227 | `result_indicator_document_link_category_code` | string | `string` | 8,303 | 0 | 100.00% |
| 228 | `result_indicator_document_link_language_code` | string | `string` | 8,303 | 0 | 100.00% |
| 229 | `result_indicator_document_link_document_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 230 | `result_indicator_reference_vocabulary` | string | `string` | 7,164 | 1,139 | 86.28% |
| 231 | `result_indicator_reference_code` | string | `string` | 7,164 | 1,139 | 86.28% |
| 232 | `result_indicator_reference_indicator_uri` | string | `string` | 7,551 | 752 | 90.94% |
| 233 | `result_indicator_baseline_iso_date` | string | `string` | 7,950 | 353 | 95.75% |
| 234 | `result_indicator_baseline_year` | string | `string` | 6,470 | 1,833 | 77.92% |
| 235 | `result_indicator_baseline_value` | string | `string` | 6,687 | 1,616 | 80.54% |
| 236 | `result_indicator_baseline_location_ref` | string | `string` | 8,295 | 8 | 99.90% |
| 237 | `result_indicator_baseline_dimension_name` | string | `string` | 8,297 | 6 | 99.93% |
| 238 | `result_indicator_baseline_dimension_value` | string | `string` | 8,297 | 6 | 99.93% |
| 239 | `result_indicator_baseline_document_link_url` | string | `string` | 8,303 | 0 | 100.00% |
| 240 | `result_indicator_baseline_document_link_format` | string | `string` | 8,303 | 0 | 100.00% |
| 241 | `result_indicator_baseline_document_link_title_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 242 | `result_indicator_baseline_document_link_title_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 243 | `result_indicator_baseline_document_link_description_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 244 | `result_indicator_baseline_document_link_description_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 245 | `result_indicator_baseline_document_link_category_code` | string | `string` | 8,303 | 0 | 100.00% |
| 246 | `result_indicator_baseline_document_link_language_code` | string | `string` | 8,303 | 0 | 100.00% |
| 247 | `result_indicator_baseline_document_link_document_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 248 | `result_indicator_baseline_comment_narrative` | string | `string` | 8,247 | 56 | 99.33% |
| 249 | `result_indicator_baseline_comment_narrative_xml_lang` | string | `string` | 7,199 | 1,104 | 86.70% |
| 250 | `result_indicator_period_period_start_iso_date` | string | `string` | 6,350 | 1,953 | 76.48% |
| 251 | `result_indicator_period_period_end_iso_date` | string | `string` | 6,350 | 1,953 | 76.48% |
| 252 | `result_indicator_period_target_value` | string | `string` | 6,791 | 1,512 | 81.79% |
| 253 | `result_indicator_period_target_location_ref` | string | `string` | 7,611 | 692 | 91.67% |
| 254 | `result_indicator_period_target_dimension_name` | string | `string` | 7,613 | 690 | 91.69% |
| 255 | `result_indicator_period_target_dimension_value` | string | `string` | 7,613 | 690 | 91.69% |
| 256 | `result_indicator_period_target_comment_narrative` | string | `string` | 8,045 | 258 | 96.89% |
| 257 | `result_indicator_period_target_comment_narrative_xml_lang` | string | `string` | 7,215 | 1,088 | 86.90% |
| 258 | `result_indicator_period_target_document_link_url` | string | `string` | 8,303 | 0 | 100.00% |
| 259 | `result_indicator_period_target_document_link_format` | string | `string` | 8,303 | 0 | 100.00% |
| 260 | `result_indicator_period_target_document_link_title_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 261 | `result_indicator_period_target_document_link_title_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 262 | `result_indicator_period_target_document_link_description_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 263 | `result_indicator_period_target_document_link_description_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 264 | `result_indicator_period_target_document_link_category_code` | string | `string` | 8,303 | 0 | 100.00% |
| 265 | `result_indicator_period_target_document_link_language_code` | string | `string` | 8,303 | 0 | 100.00% |
| 266 | `result_indicator_period_target_document_link_document_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 267 | `result_indicator_period_actual_value` | string | `string` | 6,873 | 1,430 | 82.78% |
| 268 | `result_indicator_period_actual_location_ref` | string | `string` | 7,609 | 694 | 91.64% |
| 269 | `result_indicator_period_actual_dimension_name` | string | `string` | 7,610 | 693 | 91.65% |
| 270 | `result_indicator_period_actual_dimension_value` | string | `string` | 7,610 | 693 | 91.65% |
| 271 | `result_indicator_period_actual_comment_narrative` | string | `string` | 8,207 | 96 | 98.84% |
| 272 | `result_indicator_period_actual_comment_narrative_xml_lang` | string | `string` | 7,206 | 1,097 | 86.79% |
| 273 | `result_indicator_period_actual_document_link_url` | string | `string` | 8,303 | 0 | 100.00% |
| 274 | `result_indicator_period_actual_document_link_format` | string | `string` | 8,303 | 0 | 100.00% |
| 275 | `result_indicator_period_actual_document_link_title_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 276 | `result_indicator_period_actual_document_link_title_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 277 | `result_indicator_period_actual_document_link_description_narrative` | string | `string` | 8,303 | 0 | 100.00% |
| 278 | `result_indicator_period_actual_document_link_description_narrative_xml_lang` | string | `string` | 8,303 | 0 | 100.00% |
| 279 | `result_indicator_period_actual_document_link_category_code` | string | `string` | 8,303 | 0 | 100.00% |
| 280 | `result_indicator_period_actual_document_link_language_code` | string | `string` | 8,303 | 0 | 100.00% |
| 281 | `result_indicator_period_actual_document_link_document_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 282 | `crs_add_other_flags_code` | string | `int` | 8,297 | 6 | 99.93% |
| 283 | `crs_add_other_flags_significance` | string | `boolean` | 8,297 | 6 | 99.93% |
| 284 | `crs_add_loan_terms_rate_1` | string | `string` | 8,303 | 0 | 100.00% |
| 285 | `crs_add_loan_terms_rate_2` | string | `string` | 8,303 | 0 | 100.00% |
| 286 | `crs_add_loan_terms_repayment_type_code` | string | `string` | 8,303 | 0 | 100.00% |
| 287 | `crs_add_loan_terms_repayment_plan_code` | string | `string` | 8,303 | 0 | 100.00% |
| 288 | `crs_add_loan_terms_commitment_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 289 | `crs_add_loan_terms_repayment_first_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 290 | `crs_add_loan_terms_repayment_final_date_iso_date` | string | `string` | 8,303 | 0 | 100.00% |
| 291 | `crs_add_loan_status_year` | string | `string` | 8,303 | 0 | 100.00% |
| 292 | `crs_add_loan_status_currency` | string | `string` | 8,303 | 0 | 100.00% |
| 293 | `crs_add_loan_status_value_date` | string | `string` | 8,303 | 0 | 100.00% |
| 294 | `crs_add_loan_status_interest_received` | string | `string` | 8,303 | 0 | 100.00% |
| 295 | `crs_add_loan_status_principal_outstanding` | string | `string` | 8,303 | 0 | 100.00% |
| 296 | `crs_add_loan_status_principal_arrears` | string | `string` | 8,303 | 0 | 100.00% |
| 297 | `crs_add_loan_status_interest_arrears` | string | `string` | 8,303 | 0 | 100.00% |
| 298 | `crs_add_channel_code` | string | `int` | 8,291 | 12 | 99.86% |
| 299 | `fss_extraction_date` | string | `string` | 8,303 | 0 | 100.00% |
| 300 | `fss_priority` | string | `string` | 8,303 | 0 | 100.00% |
| 301 | `fss_phaseout_year` | string | `string` | 8,303 | 0 | 100.00% |
| 302 | `fss_forecast` | string | `string` | 8,303 | 0 | 100.00% |
| 303 | `fss_forecast_year` | string | `string` | 8,303 | 0 | 100.00% |
| 304 | `fss_forecast_currency` | string | `string` | 8,303 | 0 | 100.00% |
| 305 | `fss_forecast_value_date` | string | `string` | 8,303 | 0 | 100.00% |