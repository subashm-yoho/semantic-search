import truststore
truststore.inject_into_ssl()
import shutil, urllib.request
from pathlib import Path

URLS = """
https://www.ifc.org/content/dam/ifc/doc/mgrt-pub/mindtree-layout-1.pdf
https://pgportal.gov.in/CPGOFFICE/Documents/CPGRAMS-Help.pdf
https://www.deendayalport.gov.in/wp-content/uploads/2022/11/19Feb2021051839PM.pdf
https://cgihambantota.gov.in/content/1687754823User%20Manual.pdf
https://www.indiapost.gov.in/gdsonlineengagement/pdf/user-manual.pdf
https://www.ard.goa.gov.in/ARD-userManual.pdf
https://jaankari.bihar.gov.in/media/actandrules/Citizen_User_Manual.pdf
https://pai.gov.in/demo/Docs/pdf/User_Manual.pdf
https://tcp.hp.gov.in/Download/UM_HPTCP_OFFICER_PORTAL.pdf
https://etaal.gov.in/etaal2/PDFDocuments/etaal%20User%20manual%20v2.0.pdf
https://services.bis.gov.in/tmp/Circular_wqly_2024-07-24.pdf
https://ddpdos.gov.in/sites/default/files/2019-12/Cyber%20Security%20Policy%20Template.pdf
https://dot.gov.in/sites/default/files/2019_11_11%20Email%20Sec.pdf?download=1
https://www.mea.gov.in/Images/CPV/National-cyber-security-policy-2013.pdf
https://www.nia.nic.in/pdf/MOA_IT%20Security_Policy_v3.0.pdf
https://it.odisha.gov.in/sites/default/files/2022-04/Website%20Guideline-Odisha.pdf
https://agwb.cag.gov.in/userfiles/files/A&EWB/Administration/Policies/E-mail_policy_of_Government_of_India_3.pdf
https://it.assam.gov.in/sites/default/files/public_utility/isms.sop__0.pdf
https://tinsukia.assam.gov.in/sites/default/files/public_utility/User%20Manual_Email%20Service%20v1.3.pdf
https://trgdiv.dopt.gov.in/igotmk/ImportantDocuments/User%20manual%20docs%202022Nov/User_Manual%20-%20MDO_Portal.pdf
https://digital.gov.au/sites/default/files/documents/2025-04/Policy%20template.docx
https://mospi.gov.in/sites/default/files/announcements/Guidelines_on_Information_Security_Practices_for_Government_employee.pdf
https://services.bis.gov.in/tmp/1734073402.pdf
https://tinsukia.assam.gov.in/sites/default/files/public_utility/eForms%20Manual%20Form%20User%20Manual%20Email%20Service.pdf
https://trgdiv.dopt.gov.in/igotmk/ImportantDocuments/User%20manual%20docs%202022Nov/User_Manual%20-%20SPV_Portal.pdf
https://nacin.gov.in/Documents/RTI/Voluntary%20Disclosure/(Annexure%203.2)%20User%20Manual%20RTI(Citizen%20Module).pdf
""".split()

data = Path("data")
old = Path("old_files")
old.mkdir(exist_ok=True)
for f in data.iterdir():
    if f.name != "empty.txt":
        shutil.move(str(f), str(old / f.name))

rows = ["# Sources", "", "| File | Source |", "|---|---|"]
for i, url in enumerate(URLS, 1):
    ext = ".docx" if url.endswith(".docx") else ".pdf"
    name = f"doc{i:02}{ext}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        content = urllib.request.urlopen(req, timeout=60).read()
        if not content.startswith((b"%PDF", b"PK")):
            raise ValueError("not a document")
        (data / name).write_bytes(content)
        rows.append(f"| {name} | {url} |")
        print("OK  ", name)
    except Exception as e:
        print("FAIL", name, e)

rows.append("| empty.txt | created for testing |")
Path("sources.md").write_text("\n".join(rows), encoding="utf-8")
print(len(rows) - 4, "files saved")
