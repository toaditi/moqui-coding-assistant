# Universal Data Model patterns in the OMS

Every entity of the Universal Data Model (UDM) in Len Silverston, *The Data Model Resource Book*, volume 1 (chapters 2 to 9) and volume 3 (chapters 1 to 9), with the OMS record that carries it. House rule D17 says when to use it.

## How to use it

1. Write the data statement first: one plain sentence for each fact the business records.
2. Find the book entity that holds that fact in the table below.
3. Use the OMS record it lists. Open its definition in the checked-out code before you rely on it.
4. A row marked `none` is a fact the OMS does not carry today. It goes to the Expert User as an open question, with the book entity named. It is never a reason for a new entity inside the design.

## The columns

- **Book entity**: the entity name as the book writes it, including its own spellings.
- **Book**: where the book first names it. `V1 ch3` is volume 1, chapter 3. `V1 app A` is volume 1, Appendix A only.
- **How**: `entity` means an OMS entity carries it. `type` means a seeded type value on a record carries it. `field` means a field on a record carries it. `none` means no OMS record carries it; a record in brackets is the one that would hold it, but its value is not seeded.
- **OMS record**: the entity, or `Entity.field` for a type or a field.
- **Note**: why, in a few words.

Mapped against the OMS framework and product components on 2026-12-05: 628 book entities; 128 entity, 130 type, 25 field, 345 none.

| Book entity | Book | How | OMS record | Note |
| :--- | :--- | :--- | :--- | :--- |
| ACCESSORY | V3 ch5 | type | `ProductAssoc.productAssocTypeId` | PRODUCT_ACCESSORY assoc; no ACCESSORY productTypeId |
| ACCOUNTING PERIOD | V1 ch8 | none |  | No CustomTimePeriod; OMS keeps no accounting |
| ACCOUNTING TRANSACTION | V1 ch8 | none |  | No AcctgTrans; accounting lives in the ERP |
| ACCOUNTING TRANSACTION TYPE | V1 ch8 | none |  | No AcctgTransType entity |
| ACTIVITY | V1 ch2 | none |  | WorkEffort fits; no ACTIVITY WorkEffortType enum seeded |
| ACTIVITY REQUEST | V1 ch2 | none |  | CommunicationEventPrpTyp fits; no purpose types seeded |
| ADDENDUM | V1 ch4 | none |  | No Agreement entities |
| AGENT | V1 ch2 | none |  | PartyRole fits; no AGENT RoleType seeded |
| AGREEMENT | V1 ch2 | none |  | No Agreement entity; Invoice.agreementId has no target |
| AGREEMENT EXHIBIT | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT GEOGRAPHICAL APPLICABILITY | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT ITEM | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT ORGANIZATION APPLICABILITY | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT PRICING PROGRAM | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT PRODUCT APPLICABILITY | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT ROLE | V1 ch2 | none |  | No Agreement entities |
| AGREEMENT ROLE TYPE | V1 ch2 | none |  | No Agreement entities |
| AGREEMENT SECTION | V1 ch4 | none |  | No Agreement entities |
| AGREEMENT TERM | V1 ch4 | none |  | No Agreement; OrderTerm holds order-level terms only |
| AGREEMENT TYPE | V1 ch4 | none |  | No Agreement entities |
| AMORTIZATION | V1 ch8 | none |  | No accounting transaction entities |
| ASSOCIATION | V1 ch2 | none |  | PartyRole fits; no ASSOCIATION RoleType seeded |
| BANK ACCOUNT | V1 ch7 | none |  | No FinAccount/EftAccount; PaymentMethod.finAccountId has no target |
| BASE PRICE | V1 ch3 | type | `ProductPrice.productPriceTypeId` | LIST_PRICE/DEFAULT_PRICE rows; no ProductPriceType entity |
| BENEFIT TYPE | V1 ch9 | none |  | No HR entities |
| BILL OF LADING | V1 ch5 | none |  | No stored shipping documents |
| BILL TO CUSTOMER | V1 ch2 | type | `PartyRole.roleTypeId` | roleTypeId BILL_TO_CUSTOMER seeded in RoleType |
| BILLING ACCOUNT | V1 ch7 | none |  | billingAccountId fields exist; no BillingAccount entity |
| BILLING ACCOUNT ROLE | V1 ch7 | none |  | No BillingAccount entities |
| BILLING ACCOUNT ROLE TYPE | V1 ch7 | none |  | No BillingAccount entities |
| BILLING FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | productFeatureTypeId BILLING_FEATURE seeded |
| BRAND | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | BRAND feature type seeded; Product.brandName also holds text |
| BUDGET | V1 ch4 | none |  | No Budget entities |
| BUDGET ITEM | V1 ch8 | none |  | No Budget entities |
| BUDGET ITEM TYPE | V1 ch8 | none |  | No Budget entities |
| BUDGET REVIEW | V1 ch8 | none |  | No Budget entities |
| BUDGET REVIEW RESULTS TYPE | V1 app A | none |  | No Budget entities |
| BUDGET REVISION | V1 ch8 | none |  | No Budget entities |
| BUDGET REVISION IMPACT | V1 ch8 | none |  | No Budget entities |
| BUDGET ROLE | V1 ch8 | none |  | No Budget entities |
| BUDGET ROLE TYPE | V1 ch8 | none |  | No Budget entities |
| BUDGET SCENARIO | V1 ch8 | none |  | No Budget entities |
| BUDGET SCENARIO APPLICATION | V1 ch8 | none |  | No Budget entities |
| BUDGET SCENARIO RULE | V1 ch8 | none |  | No Budget entities |
| BUDGET STATUS | V1 ch8 | none |  | No Budget entities |
| BUDGET STATUS TYPE | V1 ch8 | none |  | No Budget entities |
| BUDGET TYPE | V1 ch8 | none |  | No Budget entities |
| BUILDING | V1 ch2 | none |  | Facility fits; no BUILDING FacilityType seeded |
| BUSINESS RULE | V3 ch8,9 | entity | `DecisionRule` | Generic rule header with conditions and actions |
| BUSINESS RULE CATEGORY | V3 ch8,9 | entity | `RuleGroup` | Groups DecisionRules; typed by groupTypeEnumId |
| BUSINESS RULE CATEGORY CLASSIFICATION | V3 ch8,9 | field | `DecisionRule.ruleGroupId` | One group per rule, not many-to-many |
| BUSINESS RULE CATEGORY TYPE | V3 ch8,9 | type | `RuleGroup.groupTypeEnumId` | Enumeration values, e.g. ATP_RULE_GROUP_TYPE |
| BUSINESS RULE FACTOR | V3 ch8,9 | entity | `RuleCondition` | Field, operator, value per rule |
| BUSINESS RULE OUTCOME | V3 ch8,9 | entity | `RuleAction` | Action type, field, value per rule |
| BUSINESS RULE ROLE | V3 ch8 | none |  | Rules record createdByUser only; no party roles |
| BUSINESS RULE ROLE TYPE | V3 ch9 | none |  | No rule role entity |
| CANTON | V3 ch7,9 | none |  | No GEOT_CANTON geo type |
| CAPITAL BUDGET | V1 ch8 | none |  | No Budget entities |
| CAPITALIZATION | V1 ch8 | none |  | No accounting transaction entities |
| CARRIER | V1 ch5 | type | `PartyRole.roleTypeId` | roleTypeId CARRIER seeded in RoleType |
| CARRIER SHIPMENT METHOD | V1 ch5 | entity | `CarrierShipmentMethod` | Carrier party plus shipment method type |
| CASE | V1 ch2 | none |  | No CustRequest or case entity |
| CASE ROLE | V1 ch2 | none |  | No case entity |
| CASE ROLE TYPE | V1 ch2 | none |  | No case entity |
| CASE STATUS TYPE | V1 ch2 | none |  | No case entity |
| CERTIFICATION | V1 ch9 | none |  | No PartyQual entity |
| CITY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId` | GEOT_CITY enum; PostalAddress.city holds free text |
| COLOR | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | productFeatureTypeId COLOR seeded |
| COMMUNICATION EVENT | V1 ch2 | entity | `CommunicationEvent` | Defined in the shared utility layer, extended in the OMS |
| COMMUNICATION EVENT PURPOSE | V1 ch2 | entity | `CommunicationEventPurpose` | Entity exists; no readers or seeded purposes |
| COMMUNICATION EVENT PURPOSE TYPE | V1 ch2 | entity | `CommunicationEventPrpTyp` | Entity exists; no rows seeded |
| COMMUNICATION EVENT ROLE | V1 ch2 | entity | `CommunicationEventRole` | Party, role, contact mech per event |
| COMMUNICATION EVENT ROLE TYPE | V1 ch2 | entity | `RoleType` | Shared RoleType; no comm-event subset |
| COMMUNICATION EVENT STATUS TYPE | V1 ch2 | type | `StatusItem.statusTypeId` | statusTypeId COM_EVENT_STATUS |
| COMMUNICATION EVENT TYPE | V3 ch8 | entity | `CommunicationEventType` | Seeded types incl. EMAIL_COMMUNICATION, NOTE |
| COMMUNICATION EVENT WORK EFFORT | V1 ch2 | entity | `CommunicationEventWorkEff` | Written by OrderServices; WorkEffortCommEvent duplicates it |
| COMPETITOR | V1 ch2 | none |  | PartyRole fits; no COMPETITOR RoleType seeded |
| CONFERENCE | V1 ch2 | none |  | CommunicationEventPrpTyp fits; no purpose types seeded |
| CONTACT | V1 ch2 | type | `PartyRole.roleTypeId` | roleTypeId CONTACT seeded in RoleType |
| CONTACT MECHANISM | V1 ch2; V3 ch1,7,9 | entity | `ContactMech` | Supertype; infoString holds electronic addresses |
| CONTACT MECHANISM APPLICATION | V3 ch7 | none |  | No generic link; per-entity PartyContactMech, OrderContactMech etc. |
| CONTACT MECHANISM BOUNDARY | V3 ch7 | field | `PostalAddress.countryGeoId` | Also stateProvinceGeoId, countyGeoId, cityGeoId, postalCodeGeoId |
| CONTACT MECHANISM CATEGORY | V3 ch7,9 | entity | `ContactMechType` | Hierarchy via parentTypeId |
| CONTACT MECHANISM CATEGORY CLASSIFICATION | V3 ch7,9 | field | `ContactMech.contactMechTypeId` | Single type per contact mech |
| CONTACT MECHANISM CATEGORY TYPE | V3 ch7,9 | none |  | One classification scheme only |
| CONTACT MECHANISM LINK | V1 ch2 | none |  | No ContactMechLink entity |
| CONTACT MECHANISM PURPOSE | V3 ch7,9 | entity | `PartyContactMechPurpose` | Also FacilityContactMechPurpose, OrderContactMech purpose field |
| CONTACT MECHANISM PURPOSE TYPE | V1 ch2; V3 ch7,9 | entity | `ContactMechPurposeType` | Many purposes seeded |
| CONTACT MECHANISM TYPE | V1 ch2; V3 ch7,9 | entity | `ContactMechType` | POSTAL_ADDRESS, TELECOM_NUMBER, EMAIL_ADDRESS etc. |
| CONTACT MECHANISM USAGE | V3 ch7 | entity | `PartyContactMech` | Party uses contact mech, dated |
| CONTACT MECHANISM USAGE TYPE | V3 ch7,9 | none |  | No business/personal usage type; purposes only |
| CONTAINER | V1 ch3; V3 ch1 | entity | `FacilityLocation` | OFBiz location; InventoryItem.containerId has no entity |
| CONTAINER TYPE | V1 ch3 | type | `FacilityLocation.locationTypeEnumId` | FACLOC_TYPE enum: pick, bulk, staging |
| CONTEXTUAL ROLE | V3 ch3 | entity | `OrderRole` | One of many: OrderRole, FacilityParty, ProductStoreRole |
| CONTINENT | V3 ch7,9 | none |  | No GEOT_CONTINENT geo type |
| CONTRACTOR | V1 ch2 | none |  | PartyRole fits; no CONTRACTOR RoleType seeded |
| CORPORATION | V1 ch2; V3 ch1 | none |  | PartyGroup is organization; no corporation subtype |
| COST COMPONENT TYPE | V1 ch3 | none |  | No CostComponent; ProductAverageCost is different |
| COUNTRY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId` | GEOT_COUNTRY rows in GeoCountryData |
| COUNTY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId` | GEOT_COUNTY rows in the shared geo data |
| COUNTY CITY | V1 ch2; V3 ch7 | type | `Geo.geoTypeEnumId` | GEOT_COUNTY_CITY rows in GeoData_FR |
| CREDIT LINE | V1 ch8 | none |  | No accounting transaction entities |
| CREDIT MEMO | V1 ch8 | type | `Invoice.invoiceTypeId` | CUST_RTN_INVOICE; UDM's is an accounting transaction |
| CURRENCY MEASURE | V1 ch3 | type | `Uom.uomTypeEnumId` | UT_CURRENCY_MEASURE |
| CURRENCY TYPE | V3 ch8 | type | `Uom.uomTypeEnumId` | UT_CURRENCY_MEASURE |
| CUSTOMER | V1 ch2; V3 ch2,9 | type | `PartyRole.roleTypeId` | roleTypeId CUSTOMER seeded in RoleType |
| CUSTOMER CATEGORY | V3 ch9 | entity | `PartyClassificationGroup` | Party-level, not customer-role level |
| CUSTOMER CATEGORY CLASSIFICATION | V3 ch9 | entity | `PartyClassification` | Dated party-to-group link |
| CUSTOMER CATEGORY TYPE | V3 ch9 | entity | `PartyClassificationType` | e.g. SHOPIFY_CUSTOMER, PRICE_RULE_CLSIFICTN |
| CUSTOMER INDUSTRY CLASSIFICATION | V3 ch9 | none |  | PartyClassification fits; no industry type seeded |
| CUSTOMER RELATIONSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | CUSTOMER_REL seeded |
| CUSTOMER REQUIREMENT | V1 ch4 | none |  | No Requirement entity |
| CUSTOMER RETURN | V1 ch5 | type | `Shipment.shipmentTypeId` | SALES_RETURN shipment type |
| CUSTOMER RULE | V3 ch9 | none |  | DecisionRule fits; no customer rule group type |
| CUSTOMER SERVICE CALL | V1 ch2 | none |  | CommunicationEventPrpTyp fits; no purpose types seeded |
| CUSTOMER SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | SALES_SHIPMENT shipment type |
| CUSTOMER SIZE | V3 ch9 | none |  | No size classification; PartyGroup.numEmployees only |
| CUSTOMER STATUS | V3 ch9 | entity | `PartyStatus` | Party-level status history, not per role |
| CUSTOMER STATUS TYPE | V3 ch9 | type | `StatusItem.statusTypeId` | PARTY_STATUS, party-level |
| CUSTOMER TYPE | V3 ch9 | field | `OrderHeader.customerClassificationId` | Order-level CUST_CLASS_ENUM; no party-level type |
| DATA PROVIDER | V3 ch5 | none |  | PartyRole fits; no DATA_PROVIDER RoleType seeded |
| DATE PROVIDER | V3 ch9 | none |  | Likely typo of DATA PROVIDER; none |
| DECLARATIVE ROLE | V3 ch2 | entity | `PartyRole` | Party declared in a role, e.g. CUSTOMER |
| DEDUCTION | V1 ch9 | none |  | No deduction entity |
| DEDUCTION TYPE | V1 ch9 | none |  | No deduction entity |
| DEGREE | V1 ch9 | none |  | No PartyQual entity |
| DELIVERABLE | V1 ch6 | none |  | No Deliverable entity |
| DELIVERABLE TYPE | V1 ch6 | none |  | No Deliverable entity |
| DEPARTMENT | V1 ch2 | type | `PartyRole.roleTypeId` | DEPARTMENT RoleType seeded by the ERP connector |
| DEPOSIT | V1 ch7 | none |  | No FinAccountTrans; NetSuite customer deposit is different |
| DEPRECIATION | V1 ch8 | none |  | No accounting or FixedAsset entities |
| DEPRECIATION METHOD | V1 ch8 | none |  | No accounting or FixedAsset entities |
| DESIRED FEATURE | V1 ch4 | none |  | No Requirement entity |
| DIMENSION | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | DIMENSION type; uomId and numberSpecified fields |
| DISBURSEMENT | V1 ch7 | type | `Payment.paymentTypeId` | CUSTOMER_REFUND only outgoing PAYMENT_TYPE |
| DISBURSEMENT ACCTG TRANS | V1 ch8 | none |  | No accounting transaction entities |
| DISCOUNT ADJUSTMENT | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | DISCOUNT_ADJUSTMENT seeded; promos use PROMOTION_ADJUSTMENT |
| DISCOUNT COMPONENT | V1 ch3 | none |  | No discount price rules; ProductPromo stores identity only |
| DISTRIBUTION CHANNEL | V1 ch2 | type | `PartyRole.roleTypeId` | roleTypeId DISTRIBUTION_CHANNEL seeded in RoleType |
| DISTRIBUTION CHANNEL RELATIONSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | ONLINE_DISTRIBUTOR closest; no general channel type |
| DISTRUBUTOR | V1 app A | type | `PartyRole.roleTypeId` | roleTypeId DISTRIBUTOR seeded in RoleType |
| DIVISION | V1 ch2 | none |  | PartyRole fits; no DIVISION RoleType, ORGANIZATION_UNIT closest |
| DOCUMENT | V1 ch5 | none |  | Documents rendered on demand, not stored |
| DOCUMENT TYPE | V1 ch5 | type | `Enumeration.enumTypeId` | DOCUMENT_TEMPLATE_TYPE: PACKING_SLIP, PICKLIST templates |
| DROP SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | DROP_SHIPMENT shipment type seeded |
| EEOC CLASSIFICATION | V1 ch2 | none |  | No EEOC or ethnicity classification |
| ELECTRONIC ADDRESS | V1 ch2; V3 ch1,7,9 | type | `ContactMech.contactMechTypeId` | ELECTRONIC_ADDRESS; ElectronicText name match is wrong |
| EMAIL COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | EMAIL_COMMUNICATION seeded |
| EMPLOYEE | V1 ch2; V3 ch2 | type | `PartyRole.roleTypeId` | roleTypeId EMPLOYEE seeded in RoleType |
| EMPLOYEE PERFORMANCE REVIEW | V1 ch9 | none |  | No HR entities |
| EMPLOYMENT | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | EMPLOYMENT relationship type seeded |
| EMPLOYMENT AGREEMENT | V1 ch4 | none |  | No Agreement entities |
| EMPLOYMENT APPLICATION | V1 ch9 | none |  | No HR entities |
| EMPLOYMENT APPLICATION SOURCE TYPE | V1 ch9 | none |  | No HR entities |
| EMPLOYMENT APPLICATION STATUS TYPE | V1 ch9 | none |  | No HR entities |
| END USER CUSTOMER | V1 ch2 | type | `PartyRole.roleTypeId` | roleTypeId END_USER_CUSTOMER seeded in RoleType |
| ENTITY | V3 ch3,4,5,6,7 | none |  | Pattern placeholder, not a business record |
| ENTITY ASSOCIATION | V3 ch4 | none |  | Generic pattern; per-entity tables instead (ProductAssoc, OrderItemAssoc, GeoAssoc) |
| ENTITY ASSOCIATION RULE | V3 ch4 | none |  | No association rule record anywhere |
| ENTITY ASSOCIATION TYPE | V3 ch4 | none |  | Generic pattern; per-entity assoc types (OrderItemAssocType, GeoAssocType enum) |
| ENTITY CATEGORY | V3 ch5 | none |  | Generic pattern; per-domain ProductCategory, PartyClassificationGroup |
| ENTITY CATEGORY CLASSIFICATION | V3 ch5 | none |  | Generic pattern; per-domain ProductCategoryMember, PartyClassification |
| ENTITY CATEGORY ROLLUP | V3 ch5 | none |  | Generic pattern; per-domain ProductCategoryRollup |
| ENTITY CATEGORY ROLLUP TYPE | V3 ch5 | none |  | No rollup type; ProductCategoryRollup is untyped |
| ENTITY CATEGORY TYPE | V3 ch5 | none |  | Generic pattern; per-domain ProductCategoryType, PartyClassificationType |
| ENTITY CATEGORY TYPE ROLLUP | V3 ch5 | none |  | Only parentTypeId on type tables; no rollup record |
| ENTITY CATEGORY TYPE ROLLUP TYPE | V3 ch5 | none |  | No such record |
| ENTITY CATEGORY TYPE SCHEME | V3 ch5 | none |  | No category scheme record |
| ENTITY RULE | V3 ch8 | entity | `DecisionRule` | Generic rule with conditions and actions |
| ENTITY RULE FACTOR | V3 ch8 | entity | `RuleCondition` | Rule condition: fieldName, operator, fieldValue |
| ENTITY RULE OUTCOME | V3 ch8 | entity | `RuleAction` | Rule action: actionTypeEnumId, fieldValue |
| ENTITY RULE TYPE | V3 ch8 | type | `RuleGroup.groupTypeEnumId` | Rules typed through their group; enum ATP_RULE_GROUP_TYPE |
| ENTITY STATUS | V3 ch6 | entity | `EntityAuditLog` | Generic history of audited statusId; core entities use own status tables |
| ENTITY STATUS TYPE | V3 ch6 | type | `StatusItem.statusTypeId` | Statuses grouped per entity by statusTypeId |
| ENTITY TYPE | V3 ch4 | entity | `Enumeration` | Generic type store, grouped by enumTypeId |
| EQUIPMENT | V1 ch6 | none |  | No FixedAsset entity; fixedAssetId fields are orphans |
| ESTIMATED LABOR COST |  | none |  | No cost component record |
| ESTIMATED MATERIALS COST | V1 ch3 | none |  | No cost component record |
| ESTIMATED OTHER COSTS | V1 ch3 | none |  | No cost component record |
| ESTIMATED PRODUCT COST | V1 ch3 | none |  | ProductAverageCost holds actual average cost, not estimates |
| EVENT TYPE | V3 ch8 | none |  | No business event type record; DecisionRule is inventory-scoped |
| EVENT TYPE RULE | V3 ch8 | none |  | No event-type rule; RuleGroup types are ATP only |
| EVENT TYPE RULE FACTOR | V3 ch8 | none |  | No event-type rule record |
| EVENT TYPE RULE OUTCOME | V3 ch8 | none |  | No event-type rule record |
| EVENT TYPE RULE TYPE | V3 ch8 | none |  | No event-type rule record |
| EXPORT DOCUMENTATION | V1 ch5 | none |  | ShipmentContentType seeds only MANIFEST |
| EXTERNAL ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans entity in the model |
| FACE TO FACE COMMUNICATION | V1 ch9 | type | `CommunicationEvent.communicationEventTypeId` | Type FACE_TO_FACE_COMMUNI |
| FACILITY | V1 ch2; V3 ch1,7 | entity | `Facility` | Direct match |
| FACILITY CONTACT MECHANISM | V1 ch2; V3 ch7 | entity | `FacilityContactMech` | Direct match |
| FACILITY ROLE | V1 ch2 | entity | `FacilityParty` | Party plays roleTypeId at facility, dated |
| FACILITY ROLE TYPE | V1 ch2 | type | `FacilityParty.roleTypeId` | Shared RoleType values |
| FACILITY TYPE | V1 ch2 | entity | `FacilityType` | Direct match |
| FACTOR VALUE TYPE | V3 ch8,9 | field | `RuleCondition.operator` | Operator gives min/max meaning of value; approximate |
| FAMILY | V1 ch2; V3 ch1 | none |  | No family party type or role seeded |
| FAMILY MEMBER | V1 ch2 | none |  | No family member role; only BLOOD_REL relationships seeded |
| FAX COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | Type FAX_COMMUNICATION |
| FEATURE INTERACTION DEPENDENCY | V1 ch3 | none |  | No feature interaction entity; CONFIG_IACTN enum unused |
| FEATURE INTERACTION INCOMPATIBILITY | V1 ch3 | none |  | No feature interaction entity; INCOMPATIBLE enum unused |
| FEE | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Adjustment type FEE |
| FINANCIAL ACCOUNT | V1 ch7 | none |  | No FinAccount entity; finAccountId fields are orphans |
| FINANCIAL ACCOUNT ADJUSTMENT | V1 ch7 | none |  | No FinAccount entities |
| FINANCIAL ACCOUNT ROLE | V1 ch7 | none |  | No FinAccount entities |
| FINANCIAL ACCOUNT ROLE TYPE | V1 ch7 | none |  | No FinAccount entities |
| FINANCIAL ACCOUNT TRANSACTION | V1 ch7 | none |  | No FinAccountTrans entity; Payment.finAccountTransId orphan |
| FINANCIAL ACCOUNT TYPE | V1 ch7 | none |  | No FinAccount entities |
| FINANCIAL TERM | V1 ch4 | none | (`OrderTerm`) | record exists, no value seeded |
| FINISHED GOOD | V1 ch3 | type | `Product.productTypeId` | Product type FINISHED_GOOD |
| FIXED ASSET | V1 ch5 | none |  | No FixedAsset entity in the model |
| FIXED ASSET DEPRECIATION METHOD | V1 ch8 | none |  | No FixedAsset or accounting entities |
| FIXED ASSET TYPE | V1 ch6 | none |  | No FixedAsset entity in the model |
| FLOOR | V1 ch2 | none |  | No FLOOR facility type; FLOOR_* enums are count locations |
| GENERAL LEDGER ACCOUNT | V1 ch8 | none |  | No GlAccount entity; override GL fields are orphans |
| GENERAL LEDGER ACCOUNT TYPE | V1 ch8 | none |  | No GlAccount entities |
| GENERIC CONTEXTUAL ROLE | V3 ch3 | none |  | No generic role record; per-entity role tables instead |
| GEOGRAPHIC BOUNDARY | V1 ch2; V3 ch7,8,9 | entity | `Geo` | Framework Geo |
| GEOGRAPHIC BOUNDARY ASSOCIATION | V1 ch2; V3 ch7,9 | entity | `GeoAssoc` | Framework GeoAssoc |
| GEOGRAPHIC BOUNDARY ASSOCIATION TYPE | V3 ch7,9 | type | `GeoAssoc.geoAssocTypeEnumId` | Enum type GeoAssocType |
| GEOGRAPHIC BOUNDARY TYPE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId` | Enum type GeoType |
| GL BUDGET XREF | V1 ch8 | none |  | No GL or Budget entities |
| GOOD | V1 ch3 | type | `Product.productTypeId` | Product type GOOD |
| GOOD IDENTIFICATION | V1 ch3 | entity | `GoodIdentification` | Direct match |
| GOVERNMENT AGENCY | V1 ch2; V3 ch1 | none |  | No government agency subtype or role; TAX_AUTHORITY is narrower |
| HARDWARE | V3 ch5 | none |  | No HARDWARE product type seeded |
| HARDWARE FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | Feature type HARDWARE_FEATURE |
| HAZARDOUS MATERIALS DOCUMENT | V1 ch5 | none |  | No shipment document type besides MANIFEST |
| HOUSEHOLD | V1 ch2 | none |  | No household role or party type seeded |
| IDENTIFICATION TYPE | V1 ch3 | entity | `GoodIdentificationType` | Direct match |
| INCENTIVE | V1 ch4 | none |  | TermType exists; no incentive term value or use |
| INCOME CLASSIFICATION | V1 ch2 | none |  | PartyClassification slot exists; no income type seeded |
| INCOMING SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | Shipment type INCOMING_SHIPMENT |
| INDUSTRY CLASSIFICATION | V1 ch2 | none |  | PartyClassification slot exists; no industry type seeded |
| INDUSTRY TYPE | V3 ch9 | none |  | No industry type seeded |
| INFORMAL ORGANIZATION | V1 ch2; V3 ch1 | none |  | PartyType has only PERSON, PARTY_GROUP |
| INQUIRY | V1 ch2 | none |  | CommunicationEventPurpose exists; no purpose types seeded |
| INTERNAL ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans entity in the model |
| INTERNAL ORGANIZATION | V1 ch2 | type | `PartyRole.roleTypeId` | Role INTERNAL_ORGANIZATIO |
| INTERNAL REQUIREMENT | V1 ch4 | none |  | No Requirement entity; requirementId orphan |
| INVENTORY ITEM | V1 ch3; V3 ch1 | entity | `InventoryItem` | Direct match |
| INVENTORY ITEM STATUS TYPE | V1 ch3 | type | `StatusItem.statusTypeId` | Status type INVENTORY_ITEM_STTS |
| INVENTORY ITEM VARIANCE | V1 ch3 | entity | `InventoryItemVariance` | Direct match |
| INVESTMENT ACCOUNT | V1 ch7 | none |  | No FinAccount entities |
| INVOICE | V1 ch2 | entity | `Invoice` | Direct match |
| INVOICE ITEM | V1 ch7 | entity | `InvoiceItem` | Direct match |
| INVOICE ITEM TYPE | V1 ch7 | type | `InvoiceItem.invoiceItemTypeId` | Enumeration, enum type INVOICE_ITEM_TYPE |
| INVOICE ROLE | V1 ch2 | entity | `InvoiceRole` | Direct match |
| INVOICE ROLE TYPE | V1 ch2 | type | `InvoiceRole.roleTypeId` | Shared RoleType values |
| INVOICE STATUS | V1 ch7 | entity | `InvoiceStatus` | Direct match |
| INVOICE STATUS TYPE | V1 ch7 | type | `StatusItem.statusTypeId` | Status type INVOICE_STATUS |
| INVOICE TERM | V1 ch7 | none |  | No InvoiceTerm entity |
| ISBN | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Identification type ISBN |
| ITEM ISSUANCE | V1 ch5 | entity | `ItemIssuance` | Direct match |
| ITEM ISSUANCE ROLE | V1 ch5 | none |  | No ItemIssuanceRole entity; only issuedByUserLoginId |
| ITEM ISSUANCE ROLE TYPE | V1 ch5 | none |  | No ItemIssuanceRole entity |
| ITEM VARIANCE ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans entity in the model |
| LEGAL ORGANIZATION | V1 ch2; V3 ch1 | none |  | PartyType has only PERSON, PARTY_GROUP |
| LEGAL TERM | V1 ch4 | none |  | TermType exists; no legal term value or use |
| LETTER CORRESPONDENCE | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | Type LETTER_CORRESPONDENC |
| LOT | V1 ch3 | entity | `Lot` | Direct match |
| MAINTENANCE | V1 ch6 | none |  | WorkEffortType enums are order holds and system tasks |
| MANAGER | V1 ch9 | none |  | No generic MANAGER role; only WAREHOUSE_MANAGER and similar |
| MANIFEST | V1 ch5 | type | `ShipmentContent.shipmentContentTypeId` | Type MANIFEST; entity in deprecated file but read live |
| MANUFACTURER ID NO | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Identification type MANUFACTURER_ID_NO |
| MANUFACTURER SUGGESTED PRICE | V1 ch3 | none |  | LIST_PRICE holds Shopify selling price; compareAtPrice not stored |
| MARKET INTEREST | V1 ch3 | none |  | No party-type interest in category record |
| MARKETING PACKAGE | V1 ch3 | type | `Product.productTypeId` | Product type MARKETING_PKG |
| MATCHING RULE | V3 ch9 | none |  | No record matching rule; DecisionRule groups are ATP only |
| MEETING | V1 ch2 | none |  | CommunicationEventPurpose exists; no purpose types seeded |
| MINORITY CLASSIFICATION | V1 ch2 | none |  | PartyClassification slot exists; no minority type seeded |
| MISCELLANEOUS CHARGE | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Adjustment type MISCELLANEOUS_CHARGE |
| NON SERIALIZED INVENTORY ITEM | V1 ch3 | type | `InventoryItem.inventoryItemTypeId` | Type NON_SERIAL_INV_ITEM |
| NOTE | V1 ch2 | none |  | Vol1 NOTE is a financial obligation transaction; no AcctgTrans |
| OBLIGATION ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans entity in the model |
| OFFICE | V1 ch2 | none |  | No OFFICE facility type seeded |
| ONE TIME CHARGE | V1 ch3 | type | `ProductPrice.productPricePurposeId` | Purpose PURCHASE, used in code, no purpose table |
| OPERATING BUDGET | V1 ch8 | none |  | No Budget entity; OrderItem.budgetId orphan |
| OPTIONAL FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId` | Application type OPTIONAL_FEATURE |
| ORDER | V1 ch2; V3 ch1,6,7,8,9 | entity | `OrderHeader` | OFBiz name for order |
| ORDER ADJUSTMENT | V1 ch4 | entity | `OrderAdjustment` | Direct match |
| ORDER ADJUSTMENT TYPE | V1 ch4 | entity | `OrderAdjustmentType` | Direct match |
| ORDER CONTACT MECHANISM | V1 ch4; V3 ch7,9 | entity | `OrderContactMech` | Direct match |
| ORDER ELECTRONIC ADDRESS | V3 ch7 | type | `OrderContactMech.contactMechPurposeTypeId` | Purpose ORDER_EMAIL |
| ORDER FACT | V3 ch9 | entity | `OrderItemFulfillmentFact` | Item-grain fact; no separate order-grain fact |
| ORDER ITEM | V1 ch4; V3 ch1,8,9 | entity | `OrderItem` | Direct match |
| ORDER ITEM (FACT) | V3 ch9 | entity | `OrderItemFulfillmentFact` | Order item fact with quantity and price |
| ORDER ITEM ASSOCIATION | V1 ch4 | entity | `OrderItemAssoc` | Direct match |
| ORDER ITEM BILLING | V1 ch7 | entity | `OrderItemBilling` | Direct match |
| ORDER ITEM CONTACT MECHANISM | V1 ch4 | entity | `OrderItemContactMech` | Direct match |
| ORDER ITEM ROLE | V1 ch4 | none |  | No OrderItemRole; OrderRole has no item key |
| ORDER ITEM ROLE TYPE | V1 ch4 | none |  | No OrderItemRole entity |
| ORDER POSTAL ADDRESS | V3 ch7 | type | `OrderContactMech.contactMechPurposeTypeId` | Purpose SHIPPING_LOCATION/BILLING_LOCATION; also OrderItemShipGroup.contactMechId |
| ORDER REQUIREMENT COMMITMENT | V1 ch4 | none |  | No Requirement or commitment entity |
| ORDER ROLE | V1 ch2; V3 ch1,9 | entity | `OrderRole` | Direct match |
| ORDER ROLE TYPE | V1 ch2; V3 ch9 | type | `OrderRole.roleTypeId` | Shared RoleType values |
| ORDER SHIPMENT | V1 ch5 | entity | `OrderShipment` | Direct match |
| ORDER STATUS | V1 ch2; V3 ch6 | entity | `OrderStatus` | Direct match |
| ORDER STATUS TYPE | V1 ch4; V3 ch6 | type | `StatusItem.statusTypeId` | Status type ORDER_STATUS |
| ORDER TELECOMMUNICATIONS NUMBER | V3 ch7 | type | `OrderContactMech.contactMechPurposeTypeId` | Purpose PHONE_SHIPPING; also OrderItemShipGroup.telecomContactMechId |
| ORDER TERM | V1 ch4 | entity | `OrderTerm` | Direct match |
| ORDER VALUE | V1 ch3; V3 ch8 | none |  | No order value range record; no price/promo condition entity |
| ORGANIZATION | V1 ch2; V3 ch1,2,3,8,9 | entity | `PartyGroup` | OFBiz name for organization |
| ORGANIZATION CLASSIFICATION | V1 ch2 | entity | `PartyClassification` | Party-wide; no organization-only subtype |
| ORGANIZATION GL ACCOUNT | V1 ch8 | none |  | No GlAccount entities |
| ORGANIZATION PARTY CONTACT RELATIONSHIP | V1 app A | type | `PartyRelationship.partyRelationshipTypeId` | Type CONTACT_REL |
| ORGANIZATION ROLE | V1 ch2; V3 ch2 | type | `PartyRole.roleTypeId` | Roles under ORGANIZATION_ROLE parent |
| ORGANIZATION ROLLUP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | Type GROUP_ROLLUP, connector upgrade data |
| ORGANIZATION TYPE | V3 ch1 | none |  | PartyType has only PARTY_GROUP; org kinds carried as roles |
| ORGANIZATION UNIT | V1 ch2 | type | `PartyRole.roleTypeId` | Role ORGANIZATION_UNIT, connector seed |
| OTHER AGREEMENT | V1 ch4 | none |  | No Agreement entity in the model |
| OTHER AGREEMENT TERM | V1 ch4 | none |  | No Agreement entity; TermType has no such value |
| OTHER FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | Feature type OTHER_FEATURE |
| OTHER FIXED ASSET | V1 ch6 | none |  | No FixedAsset entity in the model |
| OTHER ID | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Identification type OTHER_ID |
| OTHER INFORMAL ORGANIZATION | V1 ch2 | none |  | PartyType has only PERSON, PARTY_GROUP |
| OTHER INTERNAL ACCTG TRANSACTION | V1 ch8 | none |  | No AcctgTrans entity in OMS; accounting lives in ERP. |
| OTHER OBLIGATION | V1 ch8 | none |  | No accounting obligation entities in OMS. |
| OTHER ORGANIZATION UNIT | V1 ch2 | none | (`PartyRole`) | record exists, no value seeded |
| OTHER QUOTE | V1 ch4 | none |  | No Quote entity; OrderItem.quoteId has no target. |
| OTHER SHIPPING DOCUMENTS | V1 app A | none |  | No shipping document records; documents rendered on demand. |
| OUTCOME VALUE TYPE | V3 ch8,9 | field | `RuleAction.fieldName` | Rule outcome names the field it sets; no value-type entity. |
| OUTGOING SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId=OUTGOING_SHIPMENT` | Shipment type value. |
| PACKAGING CONTENT | V1 ch5 | entity | `ShipmentPackageContent` | Shipment item quantity inside a package. |
| PACKAGING SLIP | V1 ch5 | none |  | Not stored; the fulfillment component renders PACKING_SLIP template on demand. |
| PARENT COMPANY | V3 ch9 | type | `PartyRole.roleTypeId=PARENT_ORGANIZATION` | Role seeded by the ERP connector, not the OMS core. |
| PARENT COMPANY STATUS TYPE | V3 ch9 | none |  | No status for parent company role. |
| PARENT ORGANIZATION | V1 ch2 | type | `PartyRole.roleTypeId=PARENT_ORGANIZATION` | Role seeded by the ERP connector, not the OMS core. |
| PART | V1 ch3 | none | (`Product`) | record exists, no value seeded |
| PARTNER | V1 ch2; V3 ch2,9 | none |  | No PARTNER role type seeded. |
| PARTNERSHIP | V1 ch2 | none |  | No partnership relationship type seeded. |
| PARTY | V1 ch2; V3 ch1,2,3,7,8,9 | entity | `Party` | Direct match. |
| PARTY ASSET ASSIGNMENT STATUS TYPE | V1 app A | none |  | No fixed asset model in OMS. |
| PARTY BENEFIT | V1 ch9 | none |  | No HR benefit entities. |
| PARTY CLASSIFICATION | V1 ch2 | entity | `PartyClassification` | Party in classification group, dated. |
| PARTY CONTACT MECHANISM | V1 ch2; V3 ch1,7,9 | entity | `PartyContactMech` | Direct match. |
| PARTY CONTACT MECHANISM PURPOSE | V1 ch2 | entity | `PartyContactMechPurpose` | Direct match. |
| PARTY ELECTRONIC ADDRESS | V3 ch7,9 | entity | `PartyContactMech` | Generic link; ContactMech type EMAIL_ADDRESS or ELECTRONIC_ADDRESS. |
| PARTY FIXED ASSET ASSIGNMENT | V1 ch6 | none |  | No fixed asset model in OMS. |
| PARTY POSTAL ADDRESS | V1 ch2; V3 ch7,9 | entity | `PartyContactMech` | Generic link to a PostalAddress contact mech. |
| PARTY QUALIFICATION | V1 ch9 | none |  | No HR qualification entities. |
| PARTY RATE | V1 ch6 | none |  | No rate entities. |
| PARTY RELATIONSHIP | V1 ch2; V3 ch9 | entity | `PartyRelationship` | Direct match. |
| PARTY RELATIONSHIP RULE | V3 ch9 | none |  | PartyRelationshipType holds only valid role pair, no exclusion rules. |
| PARTY RELATIONSHIP STATUS TYPE | V1 ch2 | type | `StatusItem.statusTypeId=PARTY_REL_STATUS` | PartyRelationship.statusId points here. |
| PARTY RELATIONSHIP TYPE | V1 ch2; V3 ch9 | entity | `PartyRelationshipType` | Direct match. |
| PARTY ROLE | V1 ch2; V3 ch2,3,5,9 | entity | `PartyRole` | Direct match. |
| PARTY ROLE CATEGORY | V3 ch9 | entity | `PartyClassificationGroup` | Categorizes Party, not PartyRole. |
| PARTY ROLE CATEGORY CLASSIFICATION | V3 ch9 | entity | `PartyClassification` | Classifies Party, not PartyRole. |
| PARTY ROLE CATEGORY ROLLUP | V3 ch9 | field | `PartyClassificationGroup.parentGroupId` | Single parent only, no rollup entity. |
| PARTY ROLE CATEGORY ROLLUP TYPE | V3 ch9 | none |  | Rollup is one parent field; no rollup types. |
| PARTY ROLE CATEGORY TYPE | V3 ch9 | entity | `PartyClassificationType` | Type of classification group. |
| PARTY ROLE CATEGORY TYPE ROLLUP | V3 ch9 | field | `PartyClassificationType.parentTypeId` | Single parent type field. |
| PARTY ROLE CATEGORY TYPE ROLLUP TYPE | V3 ch9 | none |  | No rollup types for classification types. |
| PARTY ROLE CATEGORY TYPE SCHEME | V3 ch9 | none |  | No classification scheme entity. |
| PARTY ROLE STATUS | V3 ch9 | none |  | PartyRole has no status; PartyStatus is per party. |
| PARTY ROLE TYPE | V1 ch2 | entity | `RoleType` | OFBiz RoleType. |
| PARTY SKILL | V1 ch6 | none |  | No skill entities. |
| PARTY TELECOMMUNICATIONS NUMBER | V3 ch7,9 | entity | `PartyContactMech` | Generic link to a TelecomNumber contact mech. |
| PARTY TYPE | V1 ch2 | entity | `PartyType` | PERSON and PARTY_GROUP seeded. |
| PAY CHECK | V1 app A | none |  | No payroll; PAYMENT_TYPE has only CUSTOMER_REFUND. |
| PAY GRADE | V1 ch9 | none |  | No HR pay entities. |
| PAY HISTORY | V1 ch9 | none |  | No HR pay entities. |
| PAYMENT | V1 ch4 | entity | `Payment` | Direct match. |
| PAYMENT ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans entity in OMS. |
| PAYMENT APPLICATION | V1 ch7 | entity | `PaymentApplication` | Direct match. |
| PAYMENT BUDGET ALLOCATION | V1 ch8 | none |  | No budget entities. |
| PAYMENT METHOD TYPE | V1 ch7 | entity | `PaymentMethodType` | Direct match. |
| PAYROLL PREFERENCE | V1 ch9 | none |  | No payroll entities. |
| PERF REVIEW ITEM TYPE | V1 ch9 | none |  | No HR performance entities. |
| PERFORMANCE NOTE | V1 ch9 | none |  | No HR performance entities. |
| PERFORMANCE REVIEW ITEM | V1 ch9 | none |  | No HR performance entities. |
| PERIOD TYPE | V1 ch8 | none |  | No time period entities in OMS. |
| PERSON | V1 ch2; V3 ch2,3,8,9 | entity | `Person` | Direct match. |
| PERSON CLASSIFICATION | V1 ch2 | entity | `PartyClassification` | Generic party classification; no person-specific type. |
| PERSON ROLE | V1 ch2; V3 ch2 | type | `PartyRole.roleTypeId=PERSON_ROLE` | Role type value. |
| PERSON TRAINING | V1 ch9 | none |  | No HR training entities. |
| PHASE | V1 ch2; V3 ch4 | none |  | WorkEffort exists; no PHASE work effort type used. |
| PHONE COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId=PHONE_COMMUNICATION` | Communication event type value. |
| PHONE NUMBER | V3 ch1 | entity | `TelecomNumber` | Contact mech subtype. |
| PICKLIST | V1 ch5 | entity | `Picklist` | Direct match. |
| PICKLIST ITEM | V1 ch5 | entity | `PicklistItem` | Deprecated; the fulfillment component picks by PicklistShipment. |
| PLANT | V1 ch2 | none |  | No PLANT facility type seeded. |
| PORT CHARGES DOCUMENT | V1 ch5 | none |  | No shipping document records. |
| POSITION | V1 ch6 | none |  | No HR position entities. |
| POSITION CLASSIFICATION TYPE | V1 ch9 | none |  | No HR position entities. |
| POSITION FULFILLMENT | V1 ch9 | none |  | No HR position entities. |
| POSITION REPORTING STRUCTURE | V1 ch9 | none |  | No HR position entities. |
| POSITION RESPONSIBILITY | V1 ch9 | none |  | No HR position entities. |
| POSITION STATUS TYPE | V1 ch9 | none |  | No HR position entities. |
| POSITION TYPE | V1 ch6 | none |  | No HR position entities. |
| POSITION TYPE CLASS | V1 ch9 | none |  | No HR position entities. |
| POSTAL ADDRESS | V1 ch2; V3 ch1,7,9 | entity | `PostalAddress` | Direct match. |
| POSTAL ADDRESS BOUNDARY | V1 ch2; V3 ch7,9 | field | `PostalAddress.stateProvinceGeoId` | Fixed Geo FK columns: country, state, county, city, postal code. |
| POSTAL ADDRESS PART | V3 ch7,9 | field | `PostalAddress.address1` | Parts are fixed columns: address1, address2, houseNumber, city. |
| POSTAL ADDRESS PART TYPE | V3 ch7,9 | none |  | Address parts are fixed columns; no part types. |
| POSTAL CODE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId=GEOT_POSTAL_CODE` | Geo boundary type; PostalAddress.postalCode holds text. |
| PREFECTURE | V3 ch7,9 | none |  | No GEOT_PREFECTURE geo type seeded. |
| PREFERENCE TYPE | V1 ch3 | none |  | No SupplierProduct entity to carry supplier preference. |
| PRICE COMPONENT | V1 ch3 | entity | `ProductPrice` | OFBiz ProductPrice. |
| PRICE COMPONENT RULE | V3 ch8 | none |  | No price rule entities in OMS. |
| PRICE COMPONENT RULE FACTOR | V3 ch8 | none |  | No price rule entities in OMS. |
| PRICE COMPONENT RULE TYPE | V3 ch8 | none |  | No price rule entities in OMS. |
| PRIORITY TYPE | V1 ch2 | field | `PartyRelationship.priorityTypeId` | Field only; no PriorityType entity. |
| PRODUCT | V1 ch3; V3 ch5,8,9 | entity | `Product` | Direct match. |
| PRODUCT AGREEMENT | V1 ch4 | none |  | No Agreement entities in OMS. |
| PRODUCT ASSOCIATION | V1 ch3 | entity | `ProductAssoc` | Direct match. |
| PRODUCT CATEGORY | V1 ch3; V3 ch5,8,9 | entity | `ProductCategory` | Direct match. |
| PRODUCT CATEGORY CLASSIFICATION | V1 ch3; V3 ch5,9 | entity | `ProductCategoryMember` | Product in category, dated. |
| PRODUCT CATEGORY ROLLUP | V1 ch3; V3 ch5 | entity | `ProductCategoryRollup` | Direct match. |
| PRODUCT CATEGORY ROLLUP TYPE | V3 ch5 | none |  | ProductCategoryRollup has no type field. |
| PRODUCT CATEGORY TYPE | V3 ch5,8,9 | entity | `ProductCategoryType` | Direct match. |
| PRODUCT CATEGORY TYPE ROLLUP | V3 ch5 | field | `ProductCategoryType.parentTypeId` | Single parent type field. |
| PRODUCT CATEGORY TYPE ROLLUP TYPE | V3 ch5 | none |  | No rollup types for category types. |
| PRODUCT CATEGORY TYPE SCHEME | V3 ch5 | none |  | No category scheme entity. |
| PRODUCT COMPLEMENT | V1 ch3 | type | `ProductAssoc.productAssocTypeId=PRODUCT_COMPLEMENT` | Product association type value. |
| PRODUCT COMPONENT | V1 ch3 | type | `ProductAssoc.productAssocTypeId=PRODUCT_COMPONENT` | Product association type value. |
| PRODUCT FAMILY | V3 ch5 | none |  | No family entity or category type; ProductCategory could hold it. |
| PRODUCT FEATURE | V1 ch3; V3 ch8 | entity | `ProductFeature` | Direct match. |
| PRODUCT FEATURE APPLICABILITY | V1 ch3 | entity | `ProductFeatureAppl` | Direct match. |
| PRODUCT FEATURE CATEGORY | V1 ch3 | field | `ProductFeature.productFeatureCategoryId` | Field only; no ProductFeatureCategory entity. |
| PRODUCT FEATURE INTERACTION | V1 ch3 | none |  | No feature interaction entity. |
| PRODUCT INCOMPATABILITY | V1 app A | type | `ProductAssoc.productAssocTypeId=PRODUCT_INCOMPATABLE` | Product association type value. |
| PRODUCT INDUSTRY CATEGORIZATION | V1 ch3 | none |  | No industry category type seeded. |
| PRODUCT LINE | V3 ch5 | none |  | No product line entity or category type. |
| PRODUCT MATERIALS CATEGORIZATION | V1 ch3 | none |  | No materials category type seeded. |
| PRODUCT OBSOLESCENCE | V1 ch3 | type | `ProductAssoc.productAssocTypeId=PRODUCT_OBSOLESCENCE` | Product association type value. |
| PRODUCT ORDER ITEM | V1 ch4 | type | `OrderItem.orderItemTypeId=PRODUCT_ORDER_ITEM` | Order item type value. |
| PRODUCT PRODUCT LINE CLASSIFICATION | V3 ch5 | none |  | No product line concept in OMS. |
| PRODUCT QUALITY | V1 ch3 | type | `ProductFeature.productFeatureTypeId=PRODUCT_QUALITY` | Product feature type value. |
| PRODUCT QUOTE | V1 ch4 | none |  | No Quote entity in OMS. |
| PRODUCT REQUIREMENT | V1 ch4 | none |  | No Requirement entity; RequirementInventoryTransfer.requirementId dangles. |
| PRODUCT SUBSTITUTE | V1 ch3 | type | `ProductAssoc.productAssocTypeId=PRODUCT_SUBSTITUTE` | Product association type value. |
| PRODUCT TYPE | V3 ch5 | entity | `ProductType` | Direct match. |
| PRODUCT USAGE CATEGORIZATION | V1 ch3 | none |  | No usage category type seeded. |
| PRODUCTION RUN | V1 ch6 | none |  | No manufacturing work effort types in OMS. |
| PROGRAM | V1 ch2 | none |  | No PROGRAM work effort type used. |
| PROJECT | V1 ch2; V3 ch3,4 | none |  | WorkEffort exists; no PROJECT work effort type used. |
| PROJECT LEAD | V3 ch3 | none |  | No projects; no project role types. |
| PROJECT ROLE | V3 ch3 | none |  | No projects; WorkEffortPartyAssignment is generic. |
| PROJECT SPONSOR | V3 ch3 | none |  | No projects; no project role types. |
| PROJECT WORKER | V3 ch3 | none |  | No projects; no project role types. |
| PROPERTY | V1 ch6 | none |  | No fixed asset model in OMS. |
| PROPOSAL | V1 ch4 | none |  | No Quote entity in OMS. |
| PROSPECT | V1 ch2 | none |  | No PROSPECT role type seeded. |
| PROVINCE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId=GEOT_PROVINCE` | Geo type value. |
| PURCHASE AGREEMENT | V1 ch4 | none |  | No Agreement entities in OMS. |
| PURCHASE INVOICE | V1 ch7 | none |  | Invoice exists; INVOICE_TYPE has only SALES and CUST_RTN. |
| PURCHASE INVOICE ITEM | V1 ch7 | none |  | InvoiceItem exists; no purchase item types seeded. |
| PURCHASE ORDER | V1 ch4 | type | `OrderHeader.orderTypeId=PURCHASE_ORDER` | Order type value. |
| PURCHASE ORDER ITEM | V1 ch4 | type | `OrderItem.OrderHeader.orderTypeId=PURCHASE_ORDER` | OrderItem under a purchase order header. |
| PURCHASE RETURN | V1 ch5 | type | `Shipment.shipmentTypeId=PURCHASE_RETURN` | Shipment type value. |
| PURCHASE SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId=PURCHASE_SHIPMENT` | Shipment type value. |
| QUALIFICATION TYPE | V1 ch9 | none |  | No HR qualification entities. |
| QUANTITY BREAK | V1 ch3; V3 ch8 | none |  | No QuantityBreak entity; only dangling ShipmentCostEstimate.quantityBreakId. |
| QUOTE | V1 ch4 | none |  | No Quote entity; OrderItem.quoteId has no target. |
| QUOTE ITEM | V1 ch4 | none |  | No Quote entity in OMS. |
| QUOTE ROLE | V1 ch4 | none |  | No Quote entity in OMS. |
| QUOTE ROLE TYPE | V1 ch4 | none |  | No Quote entity in OMS. |
| QUOTE TERM | V1 ch4 | none |  | No Quote entity in OMS. |
| RATE TYPE | V1 ch6 | none |  | No rate entities. |
| RATING TYPE | V1 ch3 | none |  | No supplier rating; Product.ratingTypeEnum is a calc mode. |
| RAW MATERIAL | V1 ch3 | type | `Product.productTypeId=RAW_MATERIAL` | Product type value. |
| REASON | V1 ch3 | type | `Enumeration.enumTypeId=IID_REASON` | Via InventoryItemVariance.reasonEnumId; VarianceReason data deprecated. |
| RECEIPT | V1 ch5 | entity | `ShipmentReceipt` | Shipment receipt record. |
| RECEIPT ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans entity in OMS. |
| RECURRING CHARGE | V1 ch3 | none |  | No recurring price type seeded; ProductPrice purpose unset. |
| REGION | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId=GEOT_REGION` | Geo type value. |
| REGULATORY AGENCY | V1 ch2 | none |  | No regulatory agency role; only TAX_AUTHORITY, DUTY_AUTHORITY. |
| REJECTION REASON | V1 ch5 | field | `ShipmentReceipt.rejectionId` | Field only; no RejectionReason entity. |
| REORDER GUIDELINE | V1 ch3 | field | `ProductFacility.reorderQuantity` | With minimumStock as reorder level, per product and facility. |
| REQUEST | V1 ch2 | none |  | No CustRequest entity in OMS. |
| REQUEST ITEM | V1 ch4 | none |  | No CustRequest entity in OMS. |
| REQUEST ROLE | V1 ch4 | none |  | No CustRequest family in OMS |
| REQUEST ROLE TYPE | V1 ch4 | none |  | No CustRequest family in OMS |
| REQUIRED FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId=REQUIRED_FEATURE` | Feature application type value |
| REQUIREMENT | V1 ch2 | none |  | No Requirement entity; RequirementInventoryTransfer.requirementId dangles |
| REQUIREMENT BUDGET ALLOCATION | V1 ch8 | none |  | No Requirement or budget entities |
| REQUIREMENT REQUEST | V1 ch4 | none |  | No Requirement or CustRequest entities |
| REQUIREMENT ROLE | V1 ch2 | none |  | No Requirement entity |
| REQUIREMENT ROLE TYPE | V1 ch2 | none |  | No Requirement entity |
| REQUIREMENT STATUS | V1 ch4 | none |  | No Requirement entity |
| REQUIREMENT STATUS TYPE | V1 ch4 | none |  | No Requirement entity or status type seeded |
| RESEARCH | V1 ch6 | none | (`WorkEffort`) | record exists, no value seeded |
| RESPONDING PARTY | V1 ch4 | none |  | No RFQ/CustRequest response tracking |
| RESPONSIBILITY TYPE | V1 ch9 | none |  | No HR position responsibility entities |
| RESUME | V1 ch9 | none |  | No HR resume entity |
| RFI | V1 ch4 | none |  | No CustRequest family in OMS |
| RFP | V1 ch4 | none |  | No CustRequest family in OMS |
| RFQ | V1 ch4 | none |  | No CustRequest family in OMS |
| ROLE TYPE | V1 ch2; V3 ch1,2,3,8,9 | entity | `RoleType` | Direct match, hierarchical via parentTypeId |
| ROOM | V1 ch2 | none | (`Facility`) | record exists, no value seeded |
| RULE FACTOR TYPE | V3 ch8,9 | field | `RuleCondition.fieldName` | Condition names the factor it tests |
| RULE FACTOR VALUE | V3 ch8,9 | field | `RuleCondition.fieldValue` | Condition holds the factor value |
| RULE OUTCOME TYPE | V3 ch8,9 | field | `RuleAction.actionTypeEnumId` | Action type enum is the outcome kind |
| RULE OUTCOME VALUE | V3 ch8,9 | field | `RuleAction.fieldValue` | Action holds the outcome value |
| SALARY STEP | V1 ch9 | none |  | No HR pay grade entities |
| SALE TYPE | V1 ch3 | none |  | ProductPrice has no sale-type factor field |
| SALES ACCTG TRANS | V1 ch8 | none |  | No AcctgTrans in OMS |
| SALES AGREEMENT | V1 ch4 | none |  | No Agreement; OrderSalesAgreement is Shopify order-edit BI fact |
| SALES FOLLOW UP | V1 ch2 | none | (`CommunicationEventPurpose`) | record exists, no value seeded |
| SALES INVOICE | V1 ch7 | type | `Invoice.invoiceTypeId=SALES_INVOICE` | Invoice type enum value |
| SALES INVOICE ITEM | V1 ch7 | entity | `InvoiceItem` | Item of an Invoice typed SALES_INVOICE |
| SALES ORDER | V1 ch4 | type | `OrderHeader.orderTypeId=SALES_ORDER` | Order type value |
| SALES ORDER ITEM | V1 ch4 | entity | `OrderItem` | Item of an OrderHeader typed SALES_ORDER |
| SALES PERSON | V3 ch9 | type | `PartyRole.roleTypeId=SALES_REP` | Party role value |
| SALES TAX | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId=SALES_TAX` | Order adjustment type value |
| SALES TAX LOOKUP | V1 ch4 | entity | `TaxAuthorityRateProduct` | Tax rate by geo, category, store |
| SALES TERRITORY | V1 ch2 | type | `Geo.geoTypeEnumId=GEOT_SALES_REGION` | Geo type enum value |
| SELECTABLE FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId=SELECTABLE_FEATURE` | Feature application type value |
| SEMINAR | V1 ch2 | none | (`CommunicationEventPurpose`) | record exists, no value seeded |
| SERIALIZED INVENTORY ITEM | V1 ch3 | type | `InventoryItem.inventoryItemTypeId=SERIALIZED_INV_ITEM` | Inventory item type value |
| SERVICE | V1 ch2 | type | `Product.productTypeId=SERVICE` | Product type value |
| SERVICE TERRITORY | V1 ch2 | type | `Geo.geoTypeEnumId=GEOT_SERVICE_REGION` | Geo type enum value |
| SHAREHOLDER | V1 ch2 | none | (`PartyRole`) | record exists, no value seeded; OWNER is not shareholder |
| SHIP TO CUSTOMER | V1 ch2 | type | `PartyRole.roleTypeId=SHIP_TO_CUSTOMER` | Party role value |
| SHIPMENT | V1 ch2; V3 ch1,6 | entity | `Shipment` | Direct match |
| SHIPMENT ITEM | V1 ch5 | entity | `ShipmentItem` | Direct match |
| SHIPMENT ITEM BILLING | V1 ch7 | field | `OrderItemBilling.itemIssuanceId` | No ShipmentItemBilling; billing links via issuance |
| SHIPMENT ITEM FEATURE | V1 ch5 | entity | `ShipmentItemFeature` | Direct match |
| SHIPMENT METHOD TYPE | V1 ch5 | entity | `ShipmentMethodType` | Direct match |
| SHIPMENT PACKAGE | V1 ch5 | entity | `ShipmentPackage` | Direct match |
| SHIPMENT RECEIPT | V1 ch5 | entity | `ShipmentReceipt` | Direct match |
| SHIPMENT RECEIPT ROLE | V1 ch5 | field | `ShipmentReceipt.receivedByUserLoginId` | Only the receiver is recorded; no role table |
| SHIPMENT RECEIPT ROLE TYPE | V1 app A | none |  | No receipt role table or type |
| SHIPMENT ROUTE SEGMENT | V1 ch5 | entity | `ShipmentRouteSegment` | Direct match |
| SHIPMENT STATUS | V1 ch2 | entity | `ShipmentStatus` | Status history row per change |
| SHIPMENT STATUS TYPE | V1 ch5 | type | `StatusItem.statusTypeId=SHIPMENT_STATUS` | Status items of shipment status type |
| SHIPPING AND HANDLING CHARGES | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId=SHIPPING_CHARGES` | Order adjustment type value |
| SHIPPING DOCUMENT | V1 ch5 | field | `ShipmentPackageRouteSeg.labelImage` | Only labels and intl invoice stored; no document entity |
| SIZE | V1 ch2 | type | `ProductFeature.productFeatureTypeId=SIZE` | Product feature type value |
| SIZE CLASSIFICATION | V1 ch2 | none | (`PartyClassificationGroup`) | record exists, no value seeded |
| SKILL TYPE | V1 ch6 | none |  | No party skill entities |
| SKU | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId=SKU` | Good identification type value |
| SOFTWARE | V3 ch5 | none | (`Product`) | record exists, no value seeded; DIGITAL_GOOD is not software |
| SOFTWARE FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId=SOFTWARE_FEATURE` | Product feature type value |
| SPECIFIC CONTEXTUAL ROLE | V3 ch3 | entity | `OrderRole` | Pattern realised per entity: OrderRole, InvoiceRole, FacilityParty |
| SPONSOR | V3 ch3 | none | (`WorkEffortPartyAssignment`) | record exists, no value seeded |
| STANDARD FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId=STANDARD_FEATURE` | Feature application type value |
| STANDARD TIME PERIOD | V1 ch8 | none |  | No CustomTimePeriod in OMS |
| STATE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId=GEOT_STATE` | Geo type enum value |
| STATE-REGION | V3 ch7,9 | type | `Geo.geoTypeEnumId=GEOT_STATE` | Geo type enum value; also GEOT_PROVINCE |
| STATUS APPLICATION | V3 ch6 | entity | `EntityAuditLog` | Generic status-change log; OMS also keeps per-entity *Status |
| STATUS TYPE | V1 ch2; V3 ch6,9 | entity | `StatusItem` | Silverston STATUS TYPE is Moqui StatusItem |
| STATUS TYPE ASSOCIATION | V3 ch6,9 | entity | `StatusFlowTransition` | Valid from-to status pairs |
| STATUS TYPE ASSOCIATION RULE | V3 ch6,9 | none |  | Transitions imply precedence only; no rule kind |
| STATUS TYPE ASSOCIATION TYPE | V3 ch6,9 | none |  | Only one association kind: transition |
| STATUS TYPE CATEGORY | V3 ch6,9 | entity | `StatusType` | Moqui StatusType groups status items |
| STATUS TYPE CATEGORY CLASSIFICATION | V3 ch6,9 | field | `StatusItem.statusTypeId` | Single category per status, not many-to-many |
| STATUS TYPE CATEGORY TYPE | V3 ch6,9 | none |  | No classification of status categories |
| SUB AGREEMENT | V1 ch4 | none |  | No Agreement entity in OMS |
| SUBASSEMBLY | V1 ch3 | type | `Product.productTypeId=SUBASSEMBLY` | Product type value |
| SUBDIVISION | V3 ch7,9 | none | (`Geo`) | record exists, no value seeded |
| SUBSIDIARY | V1 ch2 | none | (`PartyRelationship`) | record exists, no value seeded; SUB_DIVISION is not subsidiary |
| SUPPLIER | V1 ch2; V3 ch2,9 | type | `PartyRole.roleTypeId=SUPPLIER` | Party role value |
| SUPPLIER PRODUCT | V1 ch3 | none |  | No SupplierProduct entity in OMS |
| SUPPLIER RELATIONSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId=SUPPLIER_ACCOUNT` | Relationship type value |
| SUPPORT CALL | V1 ch2 | none | (`CommunicationEventPurpose`) | record exists, no value seeded |
| SURCHARGE ADJUSTMENT | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId=SURCHARGE_ADJUSTMENT` | Order adjustment type value |
| SURCHARGE COMPONENT | V1 ch3 | none |  | ProductPrice has no surcharge component; order-level only |
| TASK | V1 ch2; V3 ch4 | none | (`WorkEffort`) | record exists, no value seeded; SYSTEM_TASK is not a plan task |
| TAX AND TARIFF DOCUMENT | V1 ch5 | field | `ShipmentPackageRouteSeg.internationalInvoice` | Only intl invoice blob stored |
| TAX DUE | V1 ch8 | none |  | No tax accounting entities |
| TEAM | V1 ch2; V3 ch1 | entity | `PartyGroup` | Informal group as PartyGroup; no team type |
| TELECOMMUNICATIONS NUMBER | V1 ch2; V3 ch1,7,9 | entity | `TelecomNumber` | Direct match |
| TELECOMMUNICATIONS NUMBER CLASSIFICATION | V3 ch7,9 | entity | `PartyContactMechPurpose` | Phone/fax use via purpose, per party |
| TERM TYPE | V1 ch4 | entity | `TermType` | Direct match; no values seeded |
| TERMINATION REASON | V1 ch9 | none |  | No HR employment termination entities |
| TERMINATION TYPE | V1 ch9 | none |  | No HR employment termination entities |
| TERRITORY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeEnumId=GEOT_TERRITORY` | Geo type enum value |
| THRESHOLD | V1 ch4 | none |  | Agreement term subtype; no Agreement entity |
| TIME | V3 ch9 | entity | `DateDayDimension` | Warehouse time dimension |
| TIME ENTRY | V1 ch6 | none |  | No time entry entities |
| TIME ENTRY BILLING | V1 ch7 | none |  | No time entry entities |
| TIME FREQUENCY MEASURE | V1 ch3 | type | `Uom.uomTypeEnumId=UT_TIME_FREQ_MEASURE` | UOM type enum value |
| TIMESHEET | V1 ch6 | none |  | No timesheet entities |
| TIMESHEET ROLE | V1 ch6 | none |  | No timesheet entities |
| TIMESHEET ROLE TYPE | V1 ch6 | none |  | No timesheet entities |
| TRAINING CLASS TYPE | V1 ch9 | none |  | No HR training entities |
| TRANSACTION DETAIL | V1 ch8 | none |  | No AcctgTransEntry in OMS |
| TRANSFER | V1 ch5 | type | `Shipment.shipmentTypeId=TRANSFER` | Shipment type value |
| UNEMPLOYMENT CLAIM | V1 ch9 | none |  | No HR claim entities |
| UNEMPLOYMENT CLAIM STATUS TYPE | V1 ch9 | none |  | No HR claim entities |
| UNION | V1 ch9 | none |  | No HR union entities |
| UNIT OF MEASURE | V1 ch3 | entity | `Uom` | Direct match |
| UNIT OF MEASURE CONVERSION | V1 ch3 | entity | `UomConversion` | Direct match |
| UPCA | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId=UPCA` | Good identification type value |
| UPCE | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId=UPCE` | Good identification type value |
| UTILIZATION CHARGE | V1 ch3 | field | `ProductPrice.termUomId` | Usage price per UOM; no utilization type |
| VALID CONTACT MECHANISM ROLE | V1 ch2 | none |  | No comm-event role by contact mech type rule |
| VALID RESPONSIBILITY | V1 ch9 | none |  | No HR position responsibility entities |
| VEHICLE | V1 ch5 | none |  | No FixedAsset; Delivery.fixedAssetId has no target |
| WAREHOUSE | V1 ch2 | type | `Facility.facilityTypeId=WAREHOUSE` | Facility type value |
| WEB SITE COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId=WEB_SITE_COMMUNICATI` | Communication event type value |
| WITHDRAWAL | V1 ch7 | none |  | No financial account transactions in OMS |
| WORK EFF ASSET ASSIGN STATUS TYPE | V1 ch6 | none |  | No work effort fixed asset assignment |
| WORK EFFORT | V1 ch2; V3 ch4,6 | entity | `WorkEffort` | Direct match |
| WORK EFFORT ASSIGNMENT RATE | V1 ch6 | none |  | No rate entities for work efforts |
| WORK EFFORT ASSOCIATION | V1 ch6; V3 ch4 | entity | `WorkEffortAssoc` | Direct match |
| WORK EFFORT ASSOCIATION RULE | V3 ch4 | none |  | No association rule on WorkEffortAssoc |
| WORK EFFORT ASSOCIATION TYPE | V3 ch4 | entity | `WorkEffortAssocType` | Direct match; no values seeded |
| WORK EFFORT BILLING | V1 ch7 | none |  | No work effort billing entity |
| WORK EFFORT BREAKDOWN | V1 ch6; V3 ch4 | none | (`WorkEffortAssoc`) | record exists, no value seeded |
| WORK EFFORT CONCURRENCY | V1 ch6 | none | (`WorkEffortAssoc`) | record exists, no value seeded |
| WORK EFFORT DELIVERABLE PRODUCED | V1 ch6 | none |  | No deliverable entities |
| WORK EFFORT DEPENDENCY | V1 ch6 | none | (`WorkEffortAssoc`) | record exists, no value seeded |
| WORK EFFORT FIXED ASSET ASSIGNMENT | V1 ch6 | none |  | No FixedAsset; WorkEffort.fixedAssetId deprecated |
| WORK EFFORT FIXED ASSET STANDARD | V1 ch6 | none |  | No FixedAsset standards |
| WORK EFFORT GOOD STANDARD | V1 ch6 | none |  | No WorkEffortGoodStandard in OMS |
| WORK EFFORT INVENTORY ASSIGNMENT | V1 ch6 | none |  | No work effort inventory assignment |
| WORK EFFORT INVENTORY PRODUCED | V1 ch6 | none |  | No work effort inventory produced |
| WORK EFFORT PARTY ASSIGNMENT | V1 ch6 | entity | `WorkEffortPartyAssignment` | Direct match |
| WORK EFFORT PRECEDENCY | V1 ch6 | none | (`WorkEffortAssoc`) | record exists, no value seeded |
| WORK EFFORT PRECEDENT | V3 ch4 | none | (`WorkEffortAssoc`) | record exists, no value seeded |
| WORK EFFORT PRECEDENT TYPE | V3 ch4 | entity | `WorkEffortAssocType` | Child types under parentTypeId; none seeded |
| WORK EFFORT PURPOSE TYPE | V1 ch6 | type | `Enumeration.enumTypeId=WorkEffortPurposeType` | Enum on WorkEffort.workEffortPurposeTypeId |
| WORK EFFORT ROLE TYPE | V1 ch6 | type | `RoleType.roleTypeId` | TASK_ASSIGNEE/REPORTER/WATCHER used on assignments |
| WORK EFFORT SKILL STANDARD | V1 ch6 | none |  | No skill entities in OMS |
| WORK EFFORT STATUS | V1 ch2 | entity | `WorkEffortStatus` | Status history row per change |
| WORK EFFORT STATUS TYPE | V1 ch6 | type | `StatusItem.statusTypeId=WORK_EFFORT_STATUS` | Status items of work effort type |
| WORK EFFORT TYPE | V1 ch6; V3 ch4,8 | type | `Enumeration.enumTypeId=WorkEffortType` | Enum on WorkEffort.workEffortTypeId |
| WORK EFFORT TYPE ASSOCIATION | V1 ch6 | none |  | No type-level work effort associations |
| WORK EFFORT TYPE BREAKDOWN | V1 ch6 | none |  | No type-level work effort breakdown |
| WORK EFFORT TYPE DEPENDENCY | V1 ch6 | none |  | No type-level work effort dependency |
| WORK FLOW | V1 ch6 | none | (`WorkEffort`) | record exists, no value seeded |
| WORK ORDER ITEM | V1 ch6 | none |  | No work order items in OMS |
| WORK ORDER ITEM FULFILLMENT | V1 ch6 | none |  | OrderHeaderWorkEffort links holds, not item fulfillment |
| WORK REQUIREMENT | V1 ch4 | none |  | No Requirement entity |
| WORK REQUIREMENT FULFILLMENT | V1 ch6 | none |  | No Requirement entity |
| WORKER | V1 ch6; V3 ch3,9 | none | (`PartyRole`) | record exists, no value seeded; EMPLOYEE narrower than worker |
