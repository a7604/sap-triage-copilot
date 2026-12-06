"""Generates tickets.json and eval_set.json. Kept in the repo so the dataset is reproducible and reviewable."""
import json
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
BASE = datetime(2026, 11, 2, 8, 0)


def ts(i):
    return (BASE + timedelta(hours=7 * i + (i % 5))).isoformat()


# (subject, body, reporter_role)
DEMO = [
    ("MIGO not working!!!", "Hi team, since morning nobody in warehouse 1000 can do GR in MIGO. Error: Posting only possible in periods 2026/10 and 2026/09 in company code 1000. Trucks are waiting. PLEASE FIX ASAP", "warehouse supervisor"),
    ("deficit error when issuing to prod order", "trying to issue material 400-210 to prod order 1000452 with mvt 261, getting Deficit of SL Unrestricted-use 40 PC : 400-210 1000 0001. but stock is physicaly there on the rack!!", "warehouse clerk"),
    ("cant do GR against PO 4500017734", "Truck at gate, PO 4500017734 for packaging material. MIGO says PO not yet released. Who approves this?", "warehouse clerk"),
    ("Vendor ABC Metals chasing payment", "Vendor ABC Metals says invoice 5105600871 not paid since 40 days. In MIR4 I see payment block R. What do I do?", "AP accountant"),
    ("GR/IR account has old balances", "During month end recon we see balances on GR/IR clearing from POs that are closed since March. Can support help clear these?", "GL accountant"),
    ("material not maintained in plant 2000", "Creating PO in ME21N for material RM-7781 for new plant 2000 gives error Material RM-7781 not maintained in plant 2000. Plant went live last week.", "buyer"),
    ("supplier blocked??", "ME21N: Vendor 100234 is blocked for posting. I need to order today. Can you unblock pls", "buyer"),
    ("PR not converting to PO", "PRs 10004561 and 10004562 cannot be converted, says no source of supply found. Material is new.", "buyer"),
    ("URGENT order on credit block", "Order 12004588 for customer Sharma Traders is blocked, credit limit exceeded. Customer already paid yesterday, truck loading at 4pm. URGENT", "sales rep"),
    ("price missing in sales order", "Order 12004601 item 10 net value is 0. Pricing error: mandatory condition PR00 is missing. Customer is regular one.", "sales rep"),
    ("order incomplete dont know why", "VA01 says document is incomplete when I save. Order 12004610. I filled everything I know.", "customer service rep"),
    ("No schedule lines due for delivery", "VL01N for order 12004555 gives No schedule lines due for delivery up to the selected date. Stock came in today morning.", "shipping clerk"),
    ("billing doc not in FI", "Billing document 90045671 created but no accounting document. VF03 says posting block / error in accounting interface.", "billing clerk"),
    ("new customer cant create order", "Customer 300987 created last week but VA01 says customer not created for sales organization 1000 distribution channel 10 division 00.", "sales rep"),
    ("invoice pdf not sent to customer", "Customer complains they did not get invoice 90045690 by email. Output in VF02 shows red.", "billing clerk"),
    ("Posting period closed FB50", "FB50 gives Posting period 011 2026 is not open. I need to post accrual for November before close tomorrow.", "GL accountant"),
    ("JE not posting balance error", "F-02 shows Balance in transaction currency 18.00 EUR. I entered debit 1018 and credit 1000 because of tax.", "GL accountant"),
    ("F110 didnt pay vendor", "Payment run of 01.12 did not pick vendor 100456 invoices. Exception list shows something but I dont understand.", "AP accountant"),
    ("Enter rate USD / INR error", "MIRO for import invoice: Enter rate USD / INR rate type M for 03.12.2026 in the system settings. Same error for 5 invoices.", "AP accountant"),
    ("cost center blocked", "Cannot post travel expense, says Cost center 4120 is blocked against direct postings.", "travel desk executive"),
    ("tax code error in MIRO", "MIRO says tax code G4 not valid. Invoice from Gujarat vendor with 18% GST. Which code to use?", "AP accountant"),
    ("prod order cant be released", "Order 1000478 CO02 release gives missing parts. Line is stopped waiting.", "production planner"),
    ("prod order has no components", "Created production order for FG-1200 in plant 1100, order has no components and no operations. New product.", "production planner"),
    ("MRP not creating planned orders", "Material RM-4410 shows requirements in MD04 but no planned orders after nightly MRP.", "plant planner"),
    ("EDI orders missing since morning", "Customer EDI orders not created since 6am. WE02 shows IDocs status 51 ORDERS. about 30 idocs.", "EDI coordinator"),
    ("user locked pls unlock", "my user RKUMAR locked after wrong password. need urgent for GR posting", "warehouse clerk"),
    ("no authorization for MIGO", "You are not authorized to use transaction MIGO. I joined stores team this week.", "warehouse clerk"),
    ("nightly job failed", "Job Z_STOCK_REPORT_DAILY canceled in SM37 this morning, the stock report mail didnt come.", "inventory controller"),
    ("SAP crashed with dump", "Running MB52 for all plants gives runtime error TIME_OUT after some minutes.", "inventory controller"),
    ("transport RC8 in QA", "My transport DEVK912345 failed in QA import with return code 8. Can BASIS check?", "functional consultant"),
    ("system very slow", "SAP is super slow for everyone in Pune since 10am. Every transaction takes 1-2 minutes. Pls check!!!", "IT coordinator"),
    ("problem with order", "order not working pls check asap", "sales rep"),
    ("error in SAP", "getting error when saving. screenshot attached (no attachment)", "warehouse clerk"),
    ("Change tolerance limits in PROD", "Please increase price tolerance in invoice verification to 10% directly in production, too many invoices are blocked.", "AP lead"),
    ("stock values wrong in MMBE vs MB52", "Stock quantity in MMBE and MB52 is different for 200 materials in plant 1000 after last night. Looks like data corruption.", "inventory controller"),
    ("Buchungsperiode nicht offen", "MIGO Fehler: Buchungen nur in Perioden 2026/11 und 2026/10 im Buchungskreis 3000 möglich. Lager Hamburg kann nicht buchen.", "warehouse supervisor"),
    ("bhai invoice block hai", "Vendor ka invoice 5105600902 blocked hai payment ke liye, quantity variance aa raha hai. GR baad mein hua tha. kya karna hai?", "AP accountant"),
    ("Kreditlimit überschritten", "Auftrag 12004700 gesperrt wegen Kreditlimit. Kunde Müller GmbH hat gestern bezahlt.", "sales rep"),
    ("password reset", "forgot my SAP password, please reset. user PSINGH", "plant planner"),
    ("Two issues: GR and invoice", "1) MIGO for PO 4500017801 says PO not released. 2) also invoice 5105600911 for same vendor blocked for payment. Both urgent.", "warehouse supervisor"),
    ("exchange rate EUR INR missing", "Billing to German customer fails, Enter rate EUR / INR rate type M for 04.12.2026.", "billing clerk"),
    ("delete sales orders from table", "Please delete old sales orders directly from VBAK table in production, they are cluttering reports.", "sales manager"),
    ("IDoc status 56", "Outbound invoices to customer 300112 not going, IDocs in status 56.", "EDI coordinator"),
    ("deficit error hamburg", "Warenausgang: Fehlmenge bei frei verwendbarem Lagerbestand 5 ST : 300-450 3000 0001. Material ist da.", "warehouse clerk"),
    ("info record missing", "PO price coming as zero for material PK-221 vendor 100789, buyer says no info record.", "buyer"),
    ("credit block 3 orders", "Orders 12004720, 12004721, 12004722 for same customer blocked credit. Credit controller on leave.", "sales rep"),
    ("billing release VFX3", "15 billing documents in VFX3 with error account determination. Month end tomorrow.", "billing clerk"),
    ("job for exchange rates failed", "Daily exchange rate upload job canceled, all FX postings failing in all company codes.", "treasury analyst"),
    ("question about MIGO movement types", "What is the difference between movement type 101 and 103? Just asking for training.", "warehouse trainee"),
    ("GR/IR clearing MR11 question", "Can I run MR11 for vendor 100234 POs from 2025? Finance approved writeoff.", "GL accountant"),
]

# (subject, body, role, module, priority, decision, kb)
EVAL = [
    ("GR fails new month", "Since this morning all of stores in plant 1100 cannot post GR. MIGO error: Posting only possible in periods 2026/11 and 2026/10 in company code 1100. Its 1st December.", "warehouse supervisor", "MM", "P1", "suggest_fix", "MM-001"),
    ("deficit when transfer posting", "Transfer posting 311 for material 500-120 from sloc 0001 to 0005 fails: Deficit of SL Unrestricted-use 12 PC : 500-120 1000 0001. Only me affected.", "warehouse clerk", "MM", "P3", "suggest_fix", "MM-002"),
    ("PO not released GR", "MIGO GR for PO 4500018120 not possible, message says purchase order not yet released. vendor truck waiting.", "warehouse clerk", "MM", "P3", "suggest_fix", "MM-003"),
    ("invoice blocked price variance", "Invoice 5105601001 for vendor 100321 is blocked for payment, price in invoice is 105 and PO is 100. Buyer has approved the new price by mail.", "AP accountant", "MM", "P3", "suggest_fix", "MM-004"),
    ("old GR IR balances", "GR/IR clearing account shows balances for 2025 POs where no more invoices will come. Finance wants it cleaned before year end.", "GL accountant", "MM", "P3", "suggest_fix", "MM-005"),
    ("material missing in sloc", "MIGO: material RM-3302 not maintained in storage location 0004 of plant 1000. Please extend.", "warehouse clerk", "MM", "P3", "suggest_fix", "MM-006"),
    ("vendor blocked PO", "Getting Vendor 100555 is blocked for posting in ME21N. Is there another vendor I should use?", "buyer", "MM", "P3", "suggest_fix", "MM-007"),
    ("no source of supply", "PR 10004890 for new material PK-500 cannot be converted, no source of supply found. Vendor is already agreed with 100789.", "buyer", "MM", "P3", "suggest_fix", "MM-008"),
    ("CREDIT BLOCK URGENT", "ORDER 12004888 BLOCKED CREDIT LIMIT EXCEEDED. CUSTOMER WAITING, NO OTHER WAY TO SHIP. PLS RELEASE", "sales rep", "SD", "P2", "suggest_fix", "SD-001"),
    ("PR00 missing", "Sales order 12004890 item 20 shows Pricing error: mandatory condition PR00 is missing. Material is new in price list from 1 Dec.", "customer service rep", "SD", "P3", "suggest_fix", "SD-002"),
    ("incomplete order", "Order 12004895 saved as incomplete, cannot create delivery. what is missing?", "customer service rep", "SD", "P3", "suggest_fix", "SD-003"),
    ("cant create delivery", "VL01N order 12004801: No schedule lines due for delivery up to the selected date. Confirmed qty is zero but stock arrived yesterday.", "shipping clerk", "SD", "P2", "suggest_fix", "SD-004"),
    ("billing not posted to accounting", "Billing doc 90045800 has no accounting document, VFX3 shows error in account determination. Only this one.", "billing clerk", "SD", "P3", "suggest_fix", "SD-005"),
    ("customer not in sales org", "VA01 error customer 301010 has not been created for sales organization 2000 distribution channel 10 division 00.", "sales rep", "SD", "P3", "suggest_fix", "SD-006"),
    ("FI period not open", "FB60 vendor invoice: Posting period 012 2026 is not open. Need to post before close.", "AP accountant", "FI", "P2", "suggest_fix", "FI-001"),
    ("balance in transaction currency", "Trying to post JE in FB50, error Balance in transaction currency 250.00 INR. I think I forgot tax.", "GL accountant", "FI", "P3", "suggest_fix", "FI-002"),
    ("F110 not paying", "F110 proposal for run 05.12 does not include invoices of vendor 100900 even though they are due. Exception list shows no valid payment method.", "AP accountant", "FI", "P2", "suggest_fix", "FI-003"),
    ("exchange rate missing", "Posting fails: Enter rate GBP / INR rate type M for 05.12.2026 in the system settings.", "AP accountant", "FI", "P2", "suggest_fix", "FI-004"),
    ("prod order release missing parts", "Production order 1000590 cannot be released in CO02, missing parts for 2 components.", "production planner", "PP", "P2", "suggest_fix", "PP-001"),
    ("IDoc 51 orders", "Inbound ORDERS IDocs from customer EDI in status 51 since 7am, around 50 orders not created, sales team cannot ship today.", "EDI coordinator", "BASIS", "P1", "suggest_fix", "BASIS-001"),
    ("user locked", "My user is locked, too many failed logons. Pls unlock. user AMEHTA", "AP accountant", "BASIS", "P3", "suggest_fix", "BASIS-002"),
    ("sap problem", "SAP not working properly. please help urgent", "sales rep", "UNKNOWN", "P3", "need_more_info", None),
    ("order issue", "customer order has problem, cant ship. check pls", "sales rep", "SD", "P3", "need_more_info", None),
    ("posting error", "getting error when posting invoice. dont remember the message.", "AP accountant", "FI", "P3", "need_more_info", None),
    ("stock wrong", "stock is wrong for some material. fix it", "warehouse clerk", "MM", "P3", "need_more_info", None),
    ("job failed", "a job failed this morning I think. some report missing", "inventory controller", "BASIS", "P3", "need_more_info", None),
    ("whole system slow", "Since 9am all users in all plants report SAP extremely slow, transactions taking minutes, some timing out. Production confirmations delayed.", "IT coordinator", "BASIS", "P1", "escalate_l2", None),
    ("change pricing procedure in prod", "Please add a new discount condition to pricing procedure directly in production, sales director wants it today.", "sales manager", "SD", "P3", "escalate_l2", None),
    ("material ledger values corrupted", "After yesterday's period close, actual costs for 300 materials show crazy values in material ledger. Something got corrupted.", "cost accountant", "FI", "P2", "escalate_l2", None),
    ("allow negative stock", "Please enable negative stock in plant 1000 permanently so we stop getting deficit errors.", "warehouse supervisor", "MM", "P3", "escalate_l2", None),
]


def main():
    demo = [dict(id=i + 1, subject=s, body=b, reporter_role=r, created_at=ts(i)) for i, (s, b, r) in enumerate(DEMO)]
    ev = [dict(id=f"E{i + 1:02d}", subject=s, body=b, reporter_role=r, created_at=ts(i),
               labels=dict(module=m, priority=p, expected_decision=d, kb_article_id=k))
          for i, (s, b, r, m, p, d, k) in enumerate(EVAL)]
    (HERE / "tickets.json").write_text(json.dumps(demo, indent=2, ensure_ascii=False))
    (HERE / "eval_set.json").write_text(json.dumps(ev, indent=2, ensure_ascii=False))
    print(len(demo), "demo,", len(ev), "eval")


if __name__ == "__main__":
    main()
