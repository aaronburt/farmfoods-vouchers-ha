# Privacy Policy & UK Data Protection Notice

This policy outlines how personal data is handled by the Farmfoods Vouchers integration in accordance with UK law, specifically the **Data Protection Act 2018 (DPA 2018)** and the **UK General Data Protection Regulation (UK GDPR)**.

### 1. Data Controller Position & Processing Roles
This integration is an open-source tool executed entirely on your local Home Assistant installation. 
- The maintainers, authors, and contributors of this software **do not collect, receive, store, host, or process any personal data** whatsoever.
- The maintainers are neither a **Data Controller** nor a **Data Processor** under the UK GDPR.
- You (the user) operate the software independently on your own hardware, determine the purposes and means of processing, and maintain sole custody and control of your data.

### 2. Categories of Personal Data Processed
When you configure this integration, the following data is processed locally:
- **Email Address:** Extracted from the `email_address` query parameter in your voucher URL to identify your account and create a unique entity ID.
- **Account & Campaign Tokens:** Parameters (`campaign_id`, `id`) in the voucher URL that uniquely reference your personal Farmfoods voucher page.
- **Voucher Details:** Information retrieved from Farmfoods including voucher codes, discounts, validity periods, and your local redemption status (`used` flag).

### 3. Lawful Basis for Processing
Processing of personal data is carried out strictly under the lawful bases set out in Article 6 of the UK GDPR:
- **Consent (Article 6(1)(a)):** You provide your explicit, affirmative consent by inputting your URL and confirming the authorization checkbox during integration setup.
- **User Instruction / Performance (Article 6(1)(b)):** The integration acts solely upon your explicit instruction to retrieve and display your personal vouchers.

### 4. Principles of Data Protection
- **Data Minimisation (UK GDPR Article 5(1)(c)):** Only the parameters strictly necessary to retrieve and display active vouchers are stored.
- **Storage Limitation & Erasure (UK GDPR Article 5(1)(e) & Article 17):** All configuration and voucher states reside exclusively on your local Home Assistant database. Deleting the integration entry immediately and permanently removes all associated personal data from your instance.
- **Integrity and Confidentiality (UK GDPR Article 5(1)(f)):** Data is held within your local Home Assistant environment. No external telemetry, tracking, or remote analytics are included in this software.

### 5. Outbound Requests & Third-Party Endpoints
The integration only makes outbound HTTP requests to the official Farmfoods server (`https://www.farmfoods.co.uk`) to retrieve your voucher data. No data is transferred to any other third party. Any data processed by Farmfoods Ltd remains subject to Farmfoods' own Privacy Policy and Terms of Use.

### 6. Lawful Authority & Computer Misuse Act 1990 Compliance
The voucher URL acts as an authenticated personal endpoint. In accordance with the Computer Misuse Act 1990 and UK data protection principles, you must possess lawful authority to access the endpoint and you explicitly authorize this software to query the endpoint on your behalf.


