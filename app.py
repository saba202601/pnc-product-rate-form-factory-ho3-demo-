# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd

st.set_page_config(page_title="P&C Product Rate Form Factory - FL HO3", layout="wide")

AGENTS = [
    {"Seq":1,"AgentName":"Product Intake Agent","Module":"Policy","Category":"Intake","Purpose":"Capture SME Product Owner requirement for FL HO3 product or version upgrade","ReviewTrigger":"Missing scope or unclear effective date"},
    {"Seq":2,"AgentName":"Product Classification Agent","Module":"Policy","Category":"Classification","Purpose":"Classify requirement by module, state, product and feature","ReviewTrigger":"Ambiguous module or product mapping"},
    {"Seq":3,"AgentName":"Feature Registry Agent","Module":"Enterprise","Category":"Metadata","Purpose":"Register features across Policy, Claims, Billing, CRM, ThirdParty, Reinsurance and Forms","ReviewTrigger":"New feature not in catalog"},
    {"Seq":4,"AgentName":"Engine Table Generator Agent","Module":"Enterprise","Category":"Generation","Purpose":"Generate metadata rows for required engine tables","ReviewTrigger":"Table dependency conflict"},
    {"Seq":5,"AgentName":"Coverage Configuration Agent","Module":"Coverage","Category":"Configuration","Purpose":"Create HO3 coverage definitions, limit rules, deductible rules and dependencies","ReviewTrigger":"Coverage limit conflict"},
    {"Seq":6,"AgentName":"Rating Factor Agent","Module":"Rating","Category":"Configuration","Purpose":"Create base rates and factor rows for county, protection class, roof age, wind mitigation and deductible","ReviewTrigger":"Factor source missing or unapproved"},
    {"Seq":7,"AgentName":"Rating Algorithm Agent","Module":"Rating","Category":"Execution","Purpose":"Create sequential rating algorithm steps from metadata","ReviewTrigger":"Premium mismatch threshold exceeded"},
    {"Seq":8,"AgentName":"Premium Calculation Agent","Module":"Rating","Category":"Execution","Purpose":"Calculate demo HO3 premium for sample policies","ReviewTrigger":"Large variance vs old premium"},
    {"Seq":9,"AgentName":"Forms Trigger Agent","Module":"Policy Forms","Category":"Configuration","Purpose":"Determine mandatory and optional forms based on state, coverage, deductible and transaction","ReviewTrigger":"Required form missing"},
    {"Seq":10,"AgentName":"Florida Exception Agent","Module":"Policy","Category":"Rules","Purpose":"Apply Florida-specific exceptions for hurricane deductible, wind mitigation, roof, sinkhole and notices","ReviewTrigger":"Regulatory exception requires SME review"},
    {"Seq":11,"AgentName":"Underwriting Rule Agent","Module":"Policy","Category":"Rules","Purpose":"Create accept, refer, decline rules and required documents","ReviewTrigger":"Refer or decline candidate"},
    {"Seq":12,"AgentName":"Document Requirement Agent","Module":"Policy","Category":"Rules","Purpose":"Determine required documents such as wind mitigation, roof proof, photos and loss run","ReviewTrigger":"Required document missing"},
    {"Seq":13,"AgentName":"Third-Party Validation Agent","Module":"ThirdParty Interface","Category":"Validation","Purpose":"Identify vendor validation needs and compare response values","ReviewTrigger":"Mismatch vs carrier data"},
    {"Seq":14,"AgentName":"Version Upgrade Agent","Module":"Enterprise","Category":"Upgrade","Purpose":"Convert old HO3 version to new version using metadata and effective dates","ReviewTrigger":"Eligibility conflict"},
    {"Seq":15,"AgentName":"Policy Migration Agent","Module":"Policy","Category":"Migration","Purpose":"Map existing in-force policy to new version fields, forms, rates and rules","ReviewTrigger":"Mapping confidence below threshold"},
    {"Seq":16,"AgentName":"Old-New Compare Agent","Module":"Enterprise","Category":"QA","Purpose":"Compare old vs new policy, premium, forms and rules","ReviewTrigger":"Mismatch above tolerance"},
    {"Seq":17,"AgentName":"QA Test Generator Agent","Module":"QA","Category":"Testing","Purpose":"Generate positive, negative and boundary scenarios from rules","ReviewTrigger":"Critical rule lacks test case"},
    {"Seq":18,"AgentName":"Regression Execution Agent","Module":"QA","Category":"Testing","Purpose":"Run sample regression scenarios and summarize pass/fail","ReviewTrigger":"Failed critical scenario"},
    {"Seq":19,"AgentName":"Rule Conflict Agent","Module":"Governance","Category":"Quality","Purpose":"Detect conflicts among rating, UW, forms and state exception rules","ReviewTrigger":"Conflict found"},
    {"Seq":20,"AgentName":"SME Approval Agent","Module":"Governance","Category":"Review","Purpose":"Route exceptions to Product Owner or SME for approval","ReviewTrigger":"SME approval required"},
    {"Seq":21,"AgentName":"Deployment Package Agent","Module":"Enterprise","Category":"Packaging","Purpose":"Generate implementation package for client environment","ReviewTrigger":"Production control needed"},
    {"Seq":22,"AgentName":"Audit Lineage Agent","Module":"Governance","Category":"Audit","Purpose":"Trace every output to requirement, source field, rule, agent and approval","ReviewTrigger":"Always logged"},
    {"Seq":23,"AgentName":"Filing Traceability Agent","Module":"Governance","Category":"Compliance","Purpose":"Link rate, form and rule change to filing reference and approval evidence","ReviewTrigger":"Filing reference missing"},
    {"Seq":24,"AgentName":"Rate Impact Agent","Module":"Rating","Category":"Analytics","Purpose":"Estimate sample premium impact by county and risk segment","ReviewTrigger":"Impact above threshold"},
    {"Seq":25,"AgentName":"State Rollout Agent","Module":"Enterprise","Category":"Rollout","Purpose":"Clone product to new state and identify required state exceptions","ReviewTrigger":"Missing state rules"},
]

ENGINE_TABLES = [
    {"Group":"Product","TableName":"ProductMaster","Purpose":"Defines HO3 product and product family","KeyColumns":"ProductCode, ProductName, LOB, Status"},
    {"Group":"Product","TableName":"ProductVersion","Purpose":"Tracks product, rate and form version by state and effective date","KeyColumns":"ProductCode, VersionNumber, State, EffectiveDate"},
    {"Group":"Product","TableName":"ProductStateAvailability","Purpose":"Defines state rollout availability and exceptions","KeyColumns":"ProductCode, State, EffectiveDate, AvailabilityStatus"},
    {"Group":"Coverage","TableName":"CoverageMaster","Purpose":"Stores coverage definitions such as Coverage A through F","KeyColumns":"CoverageCode, CoverageName, CoverageType"},
    {"Group":"Coverage","TableName":"CoverageLimitRule","Purpose":"Defines min, max and default limits by coverage and state","KeyColumns":"CoverageCode, State, MinLimit, MaxLimit"},
    {"Group":"Coverage","TableName":"CoverageDeductibleRule","Purpose":"Defines deductible options such as hurricane deductible","KeyColumns":"CoverageCode, DeductibleType, DeductibleValue, State"},
    {"Group":"Rating","TableName":"RatePlan","Purpose":"Defines rating plan header for FL HO3","KeyColumns":"RatePlanCode, ProductCode, State, Version"},
    {"Group":"Rating","TableName":"RateVersion","Purpose":"Tracks rate version and effective dates","KeyColumns":"RatePlanCode, Version, EffectiveDate, Status"},
    {"Group":"Rating","TableName":"RateFactorTable","Purpose":"Stores factor table metadata","KeyColumns":"FactorTableCode, FactorName, FactorType"},
    {"Group":"Rating","TableName":"RateFactorRow","Purpose":"Stores factor values by key","KeyColumns":"FactorTableCode, Key1, Key2, FactorValue"},
    {"Group":"Rating","TableName":"RatingAlgorithmStep","Purpose":"Defines sequence of rating calculation","KeyColumns":"StepSeq, StepName, Formula, OutputField"},
    {"Group":"Forms","TableName":"FormMaster","Purpose":"Stores policy form and endorsement definitions","KeyColumns":"FormNumber, FormName, FormType"},
    {"Group":"Forms","TableName":"FormTriggerRule","Purpose":"Rules for attaching forms","KeyColumns":"FormNumber, TriggerCondition, TransactionType, State"},
    {"Group":"UW Rules","TableName":"UWRuleMaster","Purpose":"Stores underwriting rules","KeyColumns":"RuleID, RuleName, Severity, Action"},
    {"Group":"UW Rules","TableName":"UWRuleCondition","Purpose":"Stores condition logic","KeyColumns":"RuleID, FieldName, Operator, CompareValue"},
    {"Group":"State","TableName":"StateExceptionRule","Purpose":"Stores Florida exceptions","KeyColumns":"State, ExceptionType, RuleDescription, EffectiveDate"},
    {"Group":"QA","TableName":"QATestScenario","Purpose":"Stores generated test cases","KeyColumns":"TestCaseID, ScenarioName, RequirementID"},
    {"Group":"QA","TableName":"OldNewComparison","Purpose":"Stores old vs new policy, premium and forms compare","KeyColumns":"PolicyNumber, FieldName, OldValue, NewValue"},
    {"Group":"Review","TableName":"SMEApprovalQueue","Purpose":"Stores SME approval tasks","KeyColumns":"ApprovalID, ItemType, Reason, Status, Owner"},
    {"Group":"Audit","TableName":"AuditLineage","Purpose":"Stores source-to-output traceability","KeyColumns":"LineageID, RequirementID, Source, Rule, Output"},
]

REQUIREMENTS = [
    {"RequirementID":"REQ-HO3-001","Module":"Policy","Feature":"Create FL HO3 Product","Requirement":"Create new FL Homeowners HO3 product version 2026.01","AcceptanceCriteria":"Product version is active for FL new business and renewal effective 2026-01-01","Status":"Approved"},
    {"RequirementID":"REQ-HO3-002","Module":"Coverage","Feature":"Coverage A-F Setup","Requirement":"Configure standard HO3 coverages A through F","AcceptanceCriteria":"Coverage A required; Coverage B, C and D derived from Coverage A; E and F default limits apply","Status":"Approved"},
    {"RequirementID":"REQ-HO3-003","Module":"Rating","Feature":"County Base Rate","Requirement":"Apply county base rate to Coverage A exposure","AcceptanceCriteria":"County factor must be found for Sarasota, Hillsborough, Orange and Collier","Status":"Draft"},
    {"RequirementID":"REQ-HO3-004","Module":"Rating","Feature":"Roof Age Factor","Requirement":"Apply roof age factor or referral rule","AcceptanceCriteria":"Roof age greater than 15 years requires SME review; new roof receives preferred factor","Status":"Draft"},
    {"RequirementID":"REQ-HO3-005","Module":"Rating","Feature":"Wind Mitigation Credit","Requirement":"Apply wind mitigation credit when valid document received","AcceptanceCriteria":"Credit only when WindMitigationDoc = Yes and inspection date is valid","Status":"Draft"},
    {"RequirementID":"REQ-HO3-006","Module":"Forms","Feature":"Hurricane Deductible Notice","Requirement":"Attach FL hurricane deductible notice","AcceptanceCriteria":"Mandatory when hurricane deductible applies","Status":"Approved"},
    {"RequirementID":"REQ-HO3-007","Module":"Forms","Feature":"Sinkhole Endorsement","Requirement":"Attach optional sinkhole form when selected","AcceptanceCriteria":"Optional coverage requires eligibility review and form trigger","Status":"Draft"},
    {"RequirementID":"REQ-HO3-008","Module":"UW Rules","Feature":"Prior Loss Referral","Requirement":"Refer policies with prior loss count >= 2","AcceptanceCriteria":"Action = Refer to SME Review","Status":"Draft"},
    {"RequirementID":"REQ-HO3-009","Module":"QA","Feature":"Old-New Premium Compare","Requirement":"Compare old premium to new premium for sample policies","AcceptanceCriteria":"Variance > 250 or > 10 percent requires SME approval","Status":"Approved"},
    {"RequirementID":"REQ-HO3-010","Module":"Audit","Feature":"Traceability","Requirement":"Track requirement to output lineage","AcceptanceCriteria":"Every generated rate, form, rule and output must trace to requirement and agent","Status":"Approved"},
]

COVERAGES = [
    {"CoverageCode":"COV_A","CoverageName":"Dwelling","Required":"Yes","DefaultLimitRule":"Entered by user / replacement cost","RatingMethod":"Base rate x factors","SMEReviewTrigger":"Coverage A > 1000000"},
    {"CoverageCode":"COV_B","CoverageName":"Other Structures","Required":"Yes","DefaultLimitRule":"10 percent of Coverage A","RatingMethod":"Derived from Coverage A","SMEReviewTrigger":"Override requested"},
    {"CoverageCode":"COV_C","CoverageName":"Personal Property","Required":"Yes","DefaultLimitRule":"50 percent of Coverage A","RatingMethod":"Derived from Coverage A","SMEReviewTrigger":"High contents limit"},
    {"CoverageCode":"COV_D","CoverageName":"Loss of Use","Required":"Yes","DefaultLimitRule":"20 percent of Coverage A","RatingMethod":"Derived from Coverage A","SMEReviewTrigger":"Override requested"},
    {"CoverageCode":"COV_E","CoverageName":"Personal Liability","Required":"Yes","DefaultLimitRule":"300000 default","RatingMethod":"Flat or table rate","SMEReviewTrigger":"Limit > 500000"},
    {"CoverageCode":"COV_F","CoverageName":"Medical Payments","Required":"Yes","DefaultLimitRule":"5000 default","RatingMethod":"Flat rate","SMEReviewTrigger":"Limit > 5000"},
    {"CoverageCode":"WATER_BACKUP","CoverageName":"Water Backup","Required":"Optional","DefaultLimitRule":"5000 selected","RatingMethod":"Optional premium","SMEReviewTrigger":"Prior water loss"},
    {"CoverageCode":"ORD_LAW","CoverageName":"Ordinance or Law","Required":"Optional","DefaultLimitRule":"10, 25 or 50 percent Coverage A","RatingMethod":"Factor based","SMEReviewTrigger":"High limit"},
    {"CoverageCode":"SINKHOLE","CoverageName":"Sinkhole","Required":"Optional","DefaultLimitRule":"Selected by user","RatingMethod":"Factor based","SMEReviewTrigger":"Selected = Yes"},
]

RATING_FACTORS = [
    {"Factor":"County Base Rate","Key":"Sarasota","Value":0.00230,"Type":"Rate"},
    {"Factor":"County Base Rate","Key":"Hillsborough","Value":0.00245,"Type":"Rate"},
    {"Factor":"County Base Rate","Key":"Orange","Value":0.00210,"Type":"Rate"},
    {"Factor":"County Base Rate","Key":"Collier","Value":0.00275,"Type":"Rate"},
    {"Factor":"Protection Class Factor","Key":"1-3","Value":0.92,"Type":"Factor"},
    {"Factor":"Protection Class Factor","Key":"4-6","Value":1.00,"Type":"Factor"},
    {"Factor":"Protection Class Factor","Key":"7-10","Value":1.15,"Type":"Factor"},
    {"Factor":"Roof Age Factor","Key":"0-5","Value":0.90,"Type":"Factor"},
    {"Factor":"Roof Age Factor","Key":"6-15","Value":1.00,"Type":"Factor"},
    {"Factor":"Roof Age Factor","Key":"16+","Value":1.20,"Type":"Factor"},
    {"Factor":"Wind Mitigation Factor","Key":"Yes","Value":0.85,"Type":"Factor"},
    {"Factor":"Wind Mitigation Factor","Key":"No","Value":1.00,"Type":"Factor"},
    {"Factor":"Hurricane Deductible Factor","Key":"2%","Value":1.00,"Type":"Factor"},
    {"Factor":"Hurricane Deductible Factor","Key":"5%","Value":0.92,"Type":"Factor"},
]

ALGORITHM = [
    {"Step":1,"StepName":"Get County Base Rate","Logic":"Lookup BASE_COUNTY by county and product","Exception":"Missing county rate"},
    {"Step":2,"StepName":"Calculate Base Premium","Logic":"CoverageA * BaseRate","Exception":"CoverageA missing"},
    {"Step":3,"StepName":"Apply Protection Class","Logic":"BasePremium * PCFactor","Exception":"PC not in table"},
    {"Step":4,"StepName":"Apply Roof Age","Logic":"PCPremium * RoofAgeFactor","Exception":"RoofAge > 15"},
    {"Step":5,"StepName":"Apply Wind Mitigation","Logic":"RoofPremium * WindFactor","Exception":"Credit without document"},
    {"Step":6,"StepName":"Apply Prior Loss Surcharge","Logic":"WindPremium * PriorLossFactor","Exception":"PriorLossCount >= 2"},
    {"Step":7,"StepName":"Add Optional Endorsements","Logic":"Add selected optional coverage premiums","Exception":"Optional coverage not eligible"},
    {"Step":8,"StepName":"Apply Fees and Rounding","Logic":"Round premium and add policy fee","Exception":"Premium below minimum"},
]

FORMS = [
    {"FormNumber":"HO-3-BASE","FormName":"Homeowners 3 Special Form","Mandatory":"Yes","TriggerCondition":"Product=HO3"},
    {"FormNumber":"FL-HURR-NOTICE","FormName":"Florida Hurricane Deductible Notice","Mandatory":"Yes","TriggerCondition":"State=FL and HurricaneDeductible not blank"},
    {"FormNumber":"FL-WIND-MIT","FormName":"Wind Mitigation Credit Notice","Mandatory":"Conditional","TriggerCondition":"WindMitigationDoc=Yes"},
    {"FormNumber":"HO-WATER-BACKUP","FormName":"Water Backup Endorsement","Mandatory":"Optional","TriggerCondition":"WaterBackup=Selected"},
    {"FormNumber":"HO-ORD-LAW","FormName":"Ordinance or Law Endorsement","Mandatory":"Optional","TriggerCondition":"OrdinanceLawLimit > default"},
    {"FormNumber":"FL-SINKHOLE","FormName":"Sinkhole Coverage Endorsement","Mandatory":"Optional","TriggerCondition":"Sinkhole=Selected and Eligibility=Pass"},
    {"FormNumber":"PRIVACY-NOTICE","FormName":"Privacy Notice","Mandatory":"Yes","TriggerCondition":"All policies"},
]

UW_RULES = [
    {"RuleID":"UW-001","RuleName":"Roof Age Review","Condition":"RoofAge > 15","Action":"Refer","Severity":"High","RequiredDocument":"Roof documentation"},
    {"RuleID":"UW-002","RuleName":"Prior Loss Review","Condition":"PriorLossCount >= 2","Action":"Refer","Severity":"High","RequiredDocument":"Loss run"},
    {"RuleID":"UW-003","RuleName":"Coverage A High Limit","Condition":"CoverageA > 1000000","Action":"Senior Review","Severity":"Medium","RequiredDocument":"Replacement cost estimate"},
    {"RuleID":"UW-004","RuleName":"Wind Credit Document","Condition":"WindCredit=Yes and WindMitigationDoc <> Yes","Action":"Remove credit / Request document","Severity":"High","RequiredDocument":"Wind mitigation report"},
    {"RuleID":"UW-005","RuleName":"Sinkhole Selection","Condition":"Sinkhole=Selected","Action":"Refer","Severity":"Medium","RequiredDocument":"Eligibility documentation"},
]

FL_EXCEPTIONS = [
    {"ExceptionID":"FL-001","Area":"Hurricane Deductible","Handling":"Attach FL hurricane deductible notice","SMETrigger":"Missing notice"},
    {"ExceptionID":"FL-002","Area":"Wind Mitigation","Handling":"Validate document flag and third-party match","SMETrigger":"Credit without proof"},
    {"ExceptionID":"FL-003","Area":"Roof Age","Handling":"Route roof age > 15 to SME","SMETrigger":"RoofAge > 15"},
    {"ExceptionID":"FL-004","Area":"Sinkhole","Handling":"Run eligibility and attach form if pass","SMETrigger":"Sinkhole selected"},
    {"ExceptionID":"FL-005","Area":"County/Territory","Handling":"Validate county exists in rating table","SMETrigger":"County missing"},
]

POLICIES = [
    {"PolicyNumber":"HOFL-10001","County":"Sarasota","CoverageA":500000,"ProtectionClass":"1-3","RoofAge":2,"WindMitigationDoc":"Yes","PriorLossCount":0,"HurricaneDeductible":"2%","OldPremium":3100,"WaterBackup":"No","Sinkhole":"No"},
    {"PolicyNumber":"HOFL-10002","County":"Sarasota","CoverageA":650000,"ProtectionClass":"4-6","RoofAge":9,"WindMitigationDoc":"Yes","PriorLossCount":1,"HurricaneDeductible":"2%","OldPremium":3400,"WaterBackup":"Yes","Sinkhole":"No"},
    {"PolicyNumber":"HOFL-10003","County":"Hillsborough","CoverageA":475000,"ProtectionClass":"7-10","RoofAge":18,"WindMitigationDoc":"No","PriorLossCount":2,"HurricaneDeductible":"5%","OldPremium":2850,"WaterBackup":"No","Sinkhole":"No"},
    {"PolicyNumber":"HOFL-10004","County":"Orange","CoverageA":825000,"ProtectionClass":"4-6","RoofAge":7,"WindMitigationDoc":"No","PriorLossCount":0,"HurricaneDeductible":"5%","OldPremium":4550,"WaterBackup":"Yes","Sinkhole":"No"},
    {"PolicyNumber":"HOFL-10005","County":"Collier","CoverageA":950000,"ProtectionClass":"7-10","RoofAge":19,"WindMitigationDoc":"No","PriorLossCount":1,"HurricaneDeductible":"2%","OldPremium":5200,"WaterBackup":"No","Sinkhole":"Yes"},
]

THIRD_PARTY = [
    {"Vendor":"ISO / Verisk","ValidationType":"Forms / statistical reference","UseCase":"Forms and bureau alignment","ExceptionTrigger":"Form not found"},
    {"Vendor":"CoreLogic","ValidationType":"Property characteristics","UseCase":"Roof and replacement cost validation","ExceptionTrigger":"Mismatch with carrier data"},
    {"Vendor":"LexisNexis","ValidationType":"Claims history","UseCase":"Prior loss validation","ExceptionTrigger":"Undisclosed prior losses"},
    {"Vendor":"HazardHub","ValidationType":"Hazard score","UseCase":"Territory and risk validation","ExceptionTrigger":"High hazard score"},
    {"Vendor":"Replacement Cost Vendor","ValidationType":"Replacement cost estimate","UseCase":"Coverage A adequacy","ExceptionTrigger":"Coverage A outside tolerance"},
]

def factor(table_name, key):
    for row in RATING_FACTORS:
        if row["Factor"] == table_name and row["Key"] == key:
            return float(row["Value"])
    return 1.0

def roof_bucket(age):
    if age <= 5:
        return "0-5"
    if age <= 15:
        return "6-15"
    return "16+"

def calc_premium(row):
    base = factor("County Base Rate", row["County"])
    pc = factor("Protection Class Factor", row["ProtectionClass"])
    roof = factor("Roof Age Factor", roof_bucket(row["RoofAge"]))
    wind = factor("Wind Mitigation Factor", row["WindMitigationDoc"])
    hurr = factor("Hurricane Deductible Factor", row["HurricaneDeductible"])
    prior_loss = 1.15 if row["PriorLossCount"] >= 2 else 1.05 if row["PriorLossCount"] == 1 else 1.0
    optional = 85 if row["WaterBackup"] == "Yes" else 0
    optional += 325 if row["Sinkhole"] == "Yes" else 0
    premium = row["CoverageA"] * base * pc * roof * wind * hurr * prior_loss + optional + 75
    return round(premium, 2)

policies_df = pd.DataFrame(POLICIES)
policies_df["NewPremium"] = policies_df.apply(calc_premium, axis=1)
policies_df["Variance"] = policies_df["NewPremium"] - policies_df["OldPremium"]
policies_df["ReviewRequired"] = policies_df.apply(lambda r: "Yes" if abs(r["Variance"]) > 250 or r["RoofAge"] > 15 or r["PriorLossCount"] >= 2 or r["Sinkhole"] == "Yes" else "No", axis=1)
policies_df["Recommendation"] = policies_df["ReviewRequired"].map({"Yes":"SME Review","No":"Pass / Monitor"})

qa_df = policies_df[["PolicyNumber","County","OldPremium","NewPremium","Variance","ReviewRequired","Recommendation"]].copy()
sme_df = policies_df[policies_df["ReviewRequired"] == "Yes"][["PolicyNumber","County","RoofAge","PriorLossCount","Sinkhole","Variance","Recommendation"]].copy()

module_options = ["All"] + sorted(set([a["Module"] for a in AGENTS]))
selected_module = st.sidebar.selectbox("Filter module", module_options)
st.sidebar.info("Demo mode: SME Product Owner guided configuration. Production deployment still follows client security, filings and IT controls.")
st.sidebar.metric("Agents", len(AGENTS))
st.sidebar.metric("Sample Policies", len(policies_df))
st.sidebar.metric("SME Review Items", len(sme_df))
st.sidebar.metric("Premium Variance", "${:,.0f}".format(policies_df["Variance"].sum()))

st.title("P&C Product / Rate / Form Factory Agent - FL Homeowners HO3 Demo")
st.caption("System-agnostic product, rate, form, rule, QA and version upgrade accelerator for Guidewire, Duck Creek, Majesco, Origami, Insurity or legacy systems. Demo data only.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Product", "FL HO3")
c2.metric("Agents", len(AGENTS))
c3.metric("Engine Tables", len(ENGINE_TABLES))
c4.metric("SME Queue", len(sme_df))

st.info("Factory concept: Requirement Template -> Product Metadata -> Coverage Setup -> Rating Factors -> Forms -> Rules -> QA Compare -> SME Approval -> Audit Lineage.")

tabs = st.tabs([
    "1 Dashboard","2 Requirements","3 Agents","4 Engine Tables","5 Coverages","6 Rating Factors",
    "7 Algorithm","8 Forms","9 UW Rules","10 FL Exceptions","11 Third-Party","12 Sample Policies",
    "13 Version Upgrade","14 QA Compare","15 SME Approval","16 Audit Lineage","17 Client Scope"
])

with tabs[0]:
    st.subheader("End-to-End Product / Rate / Form Factory Flow")
    flow = [
        "1. Product Owner enters FL HO3 requirement in structured template.",
        "2. Product Intake and Classification Agents identify module, feature, state, version and impact.",
        "3. Engine Table Generator creates product, coverage, rating, forms, rule, QA and audit metadata.",
        "4. Rating Agents load demo factors and build algorithm steps.",
        "5. Forms Trigger Agent attaches required FL forms and endorsements.",
        "6. Florida Exception Agent applies hurricane, wind mitigation, roof, sinkhole and notice rules.",
        "7. Version Upgrade Agent converts old policy version to new version.",
        "8. Old-New Compare Agent compares premium, forms, rules and status.",
        "9. SME Approval Agent routes exceptions only.",
        "10. Audit Lineage Agent traces every output to requirement, rule and agent."
    ]
    for line in flow:
        st.write(line)
    st.subheader("Module Summary")
    agent_df = pd.DataFrame(AGENTS)
    summary = agent_df.groupby("Module").size().reset_index(name="AgentCount")
    st.dataframe(summary, use_container_width=True)

with tabs[1]:
    st.subheader("Product Owner Requirement Template")
    st.dataframe(pd.DataFrame(REQUIREMENTS), use_container_width=True)

with tabs[2]:
    st.subheader("Expanded Agent Registry")
    agent_df = pd.DataFrame(AGENTS)
    if selected_module != "All":
        agent_df = agent_df[agent_df["Module"] == selected_module]
    st.dataframe(agent_df, use_container_width=True)
    st.download_button("Download Agent Registry CSV", agent_df.to_csv(index=False), "agent_registry.csv", "text/csv")

with tabs[3]:
    st.subheader("Engine Table Catalog")
    st.dataframe(pd.DataFrame(ENGINE_TABLES), use_container_width=True)

with tabs[4]:
    st.subheader("HO3 Coverages and Endorsements")
    st.dataframe(pd.DataFrame(COVERAGES), use_container_width=True)

with tabs[5]:
    st.subheader("Demo Rating Factors")
    st.warning("Demo factors only. Production must use carrier-approved filed rates and rules.")
    st.dataframe(pd.DataFrame(RATING_FACTORS), use_container_width=True)

with tabs[6]:
    st.subheader("Rating Algorithm Sequence")
    st.dataframe(pd.DataFrame(ALGORITHM), use_container_width=True)

with tabs[7]:
    st.subheader("Policy Forms and Endorsement Triggers")
    st.dataframe(pd.DataFrame(FORMS), use_container_width=True)

with tabs[8]:
    st.subheader("Underwriting Rules")
    st.dataframe(pd.DataFrame(UW_RULES), use_container_width=True)

with tabs[9]:
    st.subheader("Florida Exceptions")
    st.dataframe(pd.DataFrame(FL_EXCEPTIONS), use_container_width=True)

with tabs[10]:
    st.subheader("Third-Party Validation Registry")
    st.dataframe(pd.DataFrame(THIRD_PARTY), use_container_width=True)

with tabs[11]:
    st.subheader("Sample Old Policies")
    st.dataframe(pd.DataFrame(POLICIES), use_container_width=True)

with tabs[12]:
    st.subheader("Version Upgrade Scenario")
    upgrade = pd.DataFrame([
        {"UpgradeItem":"Product Version","OldVersion":"HO3-FL-2025.01","NewVersion":"HO3-FL-2026.01","EngineAction":"Create ProductVersion row","SMEApproval":"Required"},
        {"UpgradeItem":"County Rates","OldVersion":"2025 Rates","NewVersion":"2026 Rates","EngineAction":"Load RateFactorRow records","SMEApproval":"Required"},
        {"UpgradeItem":"Roof Rule","OldVersion":"Refer > 20 years","NewVersion":"Refer > 15 years","EngineAction":"Update UWRuleCondition","SMEApproval":"Required"},
        {"UpgradeItem":"Wind Mitigation","OldVersion":"Manual credit","NewVersion":"Validated credit","EngineAction":"Update validation rule","SMEApproval":"Required"},
        {"UpgradeItem":"Hurricane Notice","OldVersion":"Old notice","NewVersion":"New notice","EngineAction":"Update FormTriggerRule","SMEApproval":"Required"},
        {"UpgradeItem":"Sinkhole","OldVersion":"Not offered","NewVersion":"Optional review","EngineAction":"Create coverage and form rule","SMEApproval":"Required"},
    ])
    st.dataframe(upgrade, use_container_width=True)

with tabs[13]:
    st.subheader("Old vs New Premium QA Compare")
    st.dataframe(qa_df, use_container_width=True)
    st.download_button("Download QA Compare CSV", qa_df.to_csv(index=False), "old_new_qa_compare.csv", "text/csv")

with tabs[14]:
    st.subheader("SME Approval Queue")
    st.dataframe(sme_df, use_container_width=True)

with tabs[15]:
    st.subheader("Audit Lineage")
    lineage = pd.DataFrame([
        {"RequirementID":"REQ-HO3-003","PolicyNumber":"HOFL-10001","SourceField":"County","SourceValue":"Sarasota","RuleApplied":"BASE_COUNTY lookup","Agent":"Rating Factor Agent","OutputField":"BaseRate","OutputValue":"0.00230"},
        {"RequirementID":"REQ-HO3-004","PolicyNumber":"HOFL-10003","SourceField":"RoofAge","SourceValue":"18","RuleApplied":"RoofAge > 15 refer","Agent":"Underwriting Rule Agent","OutputField":"UWResult","OutputValue":"Refer"},
        {"RequirementID":"REQ-HO3-005","PolicyNumber":"HOFL-10001","SourceField":"WindMitigationDoc","SourceValue":"Yes","RuleApplied":"Apply wind factor 0.85","Agent":"Rating Algorithm Agent","OutputField":"WindFactor","OutputValue":"0.85"},
        {"RequirementID":"REQ-HO3-006","PolicyNumber":"HOFL-10001","SourceField":"HurricaneDeductible","SourceValue":"2%","RuleApplied":"Attach FL-HURR-NOTICE","Agent":"Forms Trigger Agent","OutputField":"FormAttached","OutputValue":"FL-HURR-NOTICE"},
        {"RequirementID":"REQ-HO3-007","PolicyNumber":"HOFL-10005","SourceField":"Sinkhole","SourceValue":"Yes","RuleApplied":"Attach FL-SINKHOLE if eligible","Agent":"Forms Trigger Agent","OutputField":"FormAttached","OutputValue":"FL-SINKHOLE"},
    ])
    st.dataframe(lineage, use_container_width=True)

with tabs[16]:
    st.subheader("Client Scope and Guardrails")
    scope = pd.DataFrame([
        {"Area":"Demo Included","Description":"FL HO3 product, rates, forms, rules, QA compare, SME approval and audit lineage with sample data"},
        {"Area":"Client Configuration","Description":"Replace demo rates, rules, forms and exceptions with carrier-approved filings and business rules"},
        {"Area":"System Integration","Description":"Map engine metadata to Guidewire, Duck Creek, Majesco, Origami, Insurity or client legacy environment"},
        {"Area":"Security","Description":"Client data remains inside approved client environment; access follows client policy"},
        {"Area":"Production Deployment","Description":"IT, security and release teams control production deployment and governance"},
        {"Area":"Business Value","Description":"Reduce manual handoffs, implementation rework, QA cycles, version upgrade risk and audit gaps"},
    ])
    st.dataframe(scope, use_container_width=True)
