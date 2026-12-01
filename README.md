<p align="center">
  <img src="assets/profile-banner.svg" alt="Ali Hayder Fawzi (TOOSHY2) — SOC Analyst &amp; Detection Engineer" width="100%">
</p>

<p align="center">
  <a href="https://github.com/TOOSHY2/Ashford-Grove-SOC">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=17&duration=3200&pause=1100&color=2DD4BF&center=true&vCenter=true&width=860&lines=SOC+Analyst+%26+Detection+Engineer+%7C+Wazuh+%C2%B7+Splunk+%C2%B7+Sysmon+%C2%B7+OPNsense;Creator+of+Ashford-Grove-SOC+%E2%80%94+100+MITRE+ATT%26CK+Detection+Scenarios;eJPT+%C2%B7+ICCA+%C2%B7+Splunk+Search+Expert+%26+Knowledge+Manager+%C2%B7+LetsDefend+SOC;Top+1%25+TryHackMe+(280%2B+Labs)+%C2%B7+%235+LetsDefend+Iraq+%C2%B7+B.Sc.+Cybersecurity+Eng." alt="Typing SVG" />
  </a>
</p>

<p align="center">
  <a href="mailto:tooshyhayder2005@gmail.com"><img alt="Email" src="https://img.shields.io/badge/Email-tooshyhayder2005%40gmail.com-0F766E?style=flat-square&logo=gmail&logoColor=white&labelColor=0B1220"></a>
  <a href="https://github.com/TOOSHY2/Ashford-Grove-SOC"><img alt="Flagship Repo" src="https://img.shields.io/badge/Flagship-Ashford--Grove--SOC-0F766E?style=flat-square&logo=github&logoColor=white&labelColor=0B1220"></a>
  <img alt="TryHackMe" src="https://img.shields.io/badge/TryHackMe-Top%201%25%20Global%20%C2%B7%20280%2B%20Labs-0F766E?style=flat-square&logo=tryhackme&logoColor=white&labelColor=0B1220">
  <img alt="LetsDefend" src="https://img.shields.io/badge/LetsDefend-%235%20in%20Iraq-0F766E?style=flat-square&labelColor=0B1220">
  <img alt="Profile Views" src="https://komarev.com/ghpvc/?username=TOOSHY2&label=PROFILE%20VIEWS&color=0F766E&style=flat-square">
</p>

---

## 🎯 Executive Summary

I am **Ali Hayder Fawzi**, a **Cybersecurity Engineering** student at **Ashur University (Baghdad)** and a **purple-minded SOC Analyst & Detection Engineer**. I combine offensive fundamentals (**eJPT**) with multi-cloud security (**ICCA**) and hands-on SIEM engineering (**Splunk Search Expert & Knowledge Manager**, **Wazuh**, **Sysmon**, **Security Onion**) to detect, investigate, and contain real-world adversary tradecraft.

<table>
<tr>
<td width="33.3%" valign="top">

<img alt="01 SOC Operations" src="https://img.shields.io/badge/01-SOC%20OPERATIONS-0F766E?style=flat-square&labelColor=0B1220">

### Alert Triage & IR

End-to-end Tier-1/Tier-2 investigation, Windows Event Log & Sysmon correlation, phishing forensics, false-positive disproving, and structured escalation handovers.

</td>
<td width="33.3%" valign="top">

<img alt="02 Detection Engineering" src="https://img.shields.io/badge/02-DETECTION%20ENGINEERING-0F766E?style=flat-square&labelColor=0B1220">

### SIEM & Rule Authoring

Splunk SPL, CIM & knowledge objects, Wazuh SIEM rules, OPNsense egress flow correlation, and MITRE ATT&CK v16 coverage mapping.

</td>
<td width="33.3%" valign="top">

<img alt="03 Offensive Context" src="https://img.shields.io/badge/03-PURPLE%20MINDSET-0F766E?style=flat-square&labelColor=0B1220">

### Adversary Emulation

eJPT-backed understanding of enumeration, web exploitation, credential harvesting, OAuth token theft, pivoting, and privilege escalation — used to build stronger detections.

</td>
</tr>
</table>

---

## 🛡️ Flagship Project — Ashford Grove SOC

> **One breach · 100 detection & investigation cases · 10-VM segmented enterprise lab · 100% open-source.**

<p align="center">
  <a href="https://github.com/TOOSHY2/Ashford-Grove-SOC">
    <img alt="Ashford-Grove-SOC Live Card" src="https://github-readme-stats.vercel.app/api/pin/?username=TOOSHY2&repo=Ashford-Grove-SOC&bg_color=0B1220&title_color=2DD4BF&text_color=CBD5E1&icon_color=2DD4BF&border_color=1E3A4C&border_radius=10" />
  </a>
</p>

<p align="center">
  <img alt="Last Commit" src="https://img.shields.io/github/last-commit/TOOSHY2/Ashford-Grove-SOC?style=flat-square&color=0F766E&labelColor=0B1220&label=LAST%20COMMIT">
  <img alt="Repo Size" src="https://img.shields.io/github/repo-size/TOOSHY2/Ashford-Grove-SOC?style=flat-square&color=0F766E&labelColor=0B1220&label=REPO%20SIZE">
  <img alt="ATT&CK Coverage" src="https://img.shields.io/badge/ATT%26CK-91%20pairs%20%C2%B7%2012%2F12%20tactics-0F766E?style=flat-square&labelColor=0B1220">
  <img alt="Live Evidence" src="https://img.shields.io/badge/Phase%202-10%2F100%20%C2%B7%2090%20screenshots-0F766E?style=flat-square&labelColor=0B1220">
</p>

| Highlight | What It Demonstrates | Direct Link |
|:---|:---|:---|
| **Full Lab Architecture** | 10 VMs across 4 isolated firewall zones (`LAN`, `DMZ`, `SOC`, `EXT-SIM`) on OPNsense, Wazuh, Security Onion & AD | [`docs/01-architecture.md`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/docs/01-architecture.md) |
| **OAuth-Consent Phishing (`AGC-009`)** | Token-based credential access (`T1528`), MFA bypass, and Identity-Layer Graph PowerShell revocation | [`AGC-009`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/scenarios/01-phishing/AGC-009-oauth-consent-phish/README.md) |
| **Zero-Click Triage & Tools (`AGC-010`)** | Custom Python offline EML forensic CLI + PowerShell Sysmon negative-evidence verifier & active quarantine | [`AGC-010`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/scenarios/01-phishing/AGC-010-user-reported-triage/README.md) |
| **Full Attack Chain (`AGC-077`)** | End-to-end breach timeline from initial credential harvest to ransomware containment & L1→L2 escalation | [`AGC-077`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/scenarios/13-full-attack-chain/AGC-077-full-chain-credential-to-ransomware/README.md) |
| **Judgment Track (`AGC-085` · `AGC-090`)** | False-positive disproving with discriminating evidence + proactive LOLBin threat hunting | [`AGC-085`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/scenarios/14-false-positive/AGC-085-offhours-service-account/README.md) · [`AGC-090`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/scenarios/15-threat-hunting/AGC-090-hunt-lolbin-parent-child/README.md) |
| **Master ATT&CK Heatmap** | Merged v16 Navigator layer (`91` technique–tactic pairs, `83` distinct techniques, `12/12` tactics) | [`attack-navigator-layer.json`](https://github.com/TOOSHY2/Ashford-Grove-SOC/blob/main/attack-navigator-layer.json) |

---

## 🎓 Interactive Credentials & Technical Profile

<details open>
<summary><b>🏅 Verified Certifications & Training (6 Completed)</b></summary>

<br>

| Certification / Program | Issuing Organization | Completed | Core Focus |
|:---|:---|:---:|:---|
| **SOC Analyst Learning Path** | LetsDefend | Apr 2026 | Alert Triage, Malware Sandbox Analysis, Playbooks, EDR |
| **INE Certified Cloud Associate (ICCA)** | INE Security | Mar 2026 | AWS, Azure & GCP IAM, Cloud Networking & Monitoring |
| **eLearnSecurity Junior Penetration Tester (eJPT)** | INE Security | Jan 2026 | Network/Web Pentesting, Exploitation, Pivoting, PrivEsc |
| **Splunk Search Expert & Knowledge Manager** | Splunk | Dec 2025 | SPL, Field Extractions, Data Models, CIM, Alerts |
| **Google Cybersecurity Professional Certificate** | Google | Nov 2025 | NIST CSF, IR Lifecycle, Linux, Python & SQL Security |
| **Python for Everybody Specialization** | University of Michigan | Feb 2025 | Python Scripting & Security Automation |

</details>

<details>
<summary><b>🛠️ Technical Stack & Blue/Purple Toolkit</b></summary>

<br>

| Domain | Technologies & Tools |
|:---|:---|
| **SIEM, EDR & Threat Intel** | `Splunk (SPL / CIM)` · `Wazuh SIEM/EDR` · `Sysmon` · `Windows Event Logs` · `VirusTotal` · `ANY.RUN` |
| **Network & Perimeter Defense** | `OPNsense Firewall` · `Security Onion (Zeek / Suricata)` · `Wireshark` · `PCAP Analysis` · `TCP/IP · DNS · DHCP` |
| **Offensive & Adversary Emulation** | `Nmap` · `Burp Suite` · `OWASP ZAP` · `Metasploit` · `Gobuster` · `Hydra` · `John the Ripper` · `LinPEAS` |
| **Cloud & Infrastructure** | `AWS` · `Microsoft Azure` · `GCP` · `Active Directory` · `Kali Linux` · `Ubuntu` · `Windows Server` · `VirtualBox` |
| **Automation & Frameworks** | `Python` · `PowerShell` · `Bash` · `C / C++` · `SQL` · `MITRE ATT&CK v16` · `NIST CSF` · `OWASP Top 10` · `PTES` |

</details>

<details>
<summary><b>🏆 Competitive Rankings & Academic Background</b></summary>

<br>

* 🥇 **TryHackMe:** **Top 1% Globally** · **Top 40 in Iraq** · **280+ Hands-On Labs Solved** (`2025–2026`)
* 🏆 **LetsDefend:** **5th Place in Iraq** (`2026`)
* 🎓 **Education:** B.Sc. Student in **Cybersecurity Engineering**, Ashur University — Baghdad, Iraq (`Oct 2024 – Present`)

</details>

---

## 📊 Live GitHub Telemetry & Activity

<p align="center">
  <img height="168" alt="TOOSHY2 GitHub Stats" src="https://github-readme-stats.vercel.app/api?username=TOOSHY2&show_icons=true&bg_color=0B1220&title_color=2DD4BF&text_color=CBD5E1&icon_color=2DD4BF&border_color=1E3A4C&border_radius=10&hide_border=false" />
  <img height="168" alt="TOOSHY2 Streak Stats" src="https://streak-stats.demolab.com?user=TOOSHY2&background=0B1220&border=1E3A4C&stroke=1E3A4C&ring=2DD4BF&fire=14B8A6&currStreakNum=F8FAFC&sideNums=F8FAFC&currStreakLabel=2DD4BF&sideLabels=94A3B8&dates=64748B&border_radius=10" />
</p>

<p align="center">
  <img width="100%" alt="TOOSHY2 Activity Graph" src="https://github-readme-activity-graph.vercel.app/graph?username=TOOSHY2&bg_color=0B1220&color=2DD4BF&line=14B8A6&point=5EEAD4&area=true&area_color=0F766E&border_color=1E3A4C&title_color=F8FAFC&custom_title=Live%20Contribution%20Telemetry%20(Last%2030%20Days)" />
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/TOOSHY2/TOOSHY2/output/github-contribution-grid-snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/TOOSHY2/TOOSHY2/output/github-contribution-grid-snake.svg">
    <img alt="Live Contribution Snake Animation" src="https://raw.githubusercontent.com/TOOSHY2/TOOSHY2/output/github-contribution-grid-snake-dark.svg" width="100%">
  </picture>
</p>

---

<p align="center">
  <sub><b>Ali Hayder Fawzi (TOOSHY2)</b> · Baghdad, Iraq · Open to Remote / International SOC Analyst &amp; Detection Engineering Opportunities</sub><br>
  <sub>📧 <a href="mailto:tooshyhayder2005@gmail.com">tooshyhayder2005@gmail.com</a> · 🛡️ <a href="https://github.com/TOOSHY2/Ashford-Grove-SOC">Ashford-Grove-SOC Portfolio</a></sub>
</p>
