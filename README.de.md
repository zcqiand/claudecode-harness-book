# Harness-Engineering: Zuverlässige Systeme rund um Claude Code bauen - Codelistings

[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | Deutsch | [Español](README.es.md)

## Über dieses Buch

»Harness-Engineering: Zuverlässige Systeme rund um Claude Code bauen« ist ein anwendungsgetriebenes Praxisbuch zum AI-Engineering. Es erläutert erstmals systematisch die Engineering-Formel »AI Agent = Modell (Model) + Engineering-Fähigkeit (Harness)« und zeigt, wie Sie von der »Gacha-artigen Interaktion« zu »kontrollierbarer Ausgabe« gelangen – das Problem liegt nicht in der Modellfähigkeit, sondern in der Engineering-Fähigkeit. Das Buch umfasst 20 Kapitel in vier Bänden: Der Band zur Control Plane vermittelt durch Vergleichsexperimente und erste Prinzipien ein Verständnis von Harness-Engineering und erklärt Kontext-Governance und Berechtigungsgrenzen. Der Band zur Execution Engine vertieft Agent Loop und Query Loop und behandelt Aufgabenzerlegung, Zusammenarbeit über mehrere Dateien, Fehlerbehebung und Persistenz. Der Band zum End-to-End-Projekt liefert ein vollständiges produktionsreifes System für den Spesen-Erstattungsworkflow. Der Band zur Skalierung behandelt Multi-Agent-Architekturen, Wissensmanagement im Team, Kostenkontrolle sowie Sicherheit und Compliance.

Technologie-Stack und Versionen: basiert auf Claude Code (Version Q2 2026) und den Modellen Claude Sonnet 4.6 / Claude Opus 4.7; die Praxisprojekte umfassen Python 3.10+ (Text-Adventure-RPG) sowie Java 21 + Spring Boot 3.3 + React 18 + PostgreSQL 16 (Spesen-Erstattungssystem) und setzen CI/CD sowie Multi-Agent-Zusammenarbeit in der Praxis um.

Zielgruppe: Studierende am Übergang in den Beruf und Quereinsteiger aus der Programmierung – Entwickler mit Python-Grundkenntnissen, die praktische Fähigkeiten in der AI-Anwendungsentwicklung erwerben wollen, sowie Ingenieure, die Claude Code in Team- und Unternehmensumgebungen skalierbar und kostengünstig einsetzen möchten. Nach der Lektüre verfügen Sie über ein Denkmodell von »Model + Harness«, können ein vollständiges System mit Datenbank, API, Frontend und Deployment liefern und Token-Verschwendung deutlich reduzieren sowie die Erfolgsquote beim ersten Versuch erhöhen.

## Merkmale dieses Buchs

**Erstens: Innovation der Kernmethodik.** Es erläutert erstmals systematisch die Engineering-Formel »AI Agent = Model + Harness«; gelehrt wird kein Bedienhandbuch für Tools, sondern eine vollständige Methodik und ein Denkrahmen für den engineeringmäßigen Einsatz von KI.

**Zweitens: Auftakt mit einem schonungslosen Vergleichsexperiment.** Derselbe Prompt wird in zwei Umgebungen ausgeführt – »nackter API-Aufruf« und »vollständiges Harness« – und die Daten zeigen den himmelweiten Unterschied der Ergebnisse. So sehen Sie den Wert des Harness-Engineerings mit eigenen Augen.

**Drittens: drei aufeinander aufbauende Praxisprojekte.** Text-Adventure-RPG, Spesen-Erstattungsworkflow und ein Multi-Agent-System für KI-Lernbegleitung decken den gesamten Bogen von der Einzelentwicklung bis zur Teamzusammenarbeit ab; jedes Projekt ist vollständig lauffähig.

**Viertens: präzise Kontrolle und Kostenorientierung.** Es werden Techniken zur präzisen Steuerung wie strukturierte Ausgabe, Constraint-Deklarationen und Kontext-Vorladen vermittelt, und die Fähigkeiten werden in deploybare Konfigurationen wie settings.json, Berechtigungen, Hooks und Headless-Modus eingebettet. Den Abschluss bilden Kostenkontrolle und Token-Ökonomie, sodass auch Teams mit begrenztem Budget KI gut nutzen können.

## Zu den Codelistings

Alle Codelistings dieses Buchs sind in diesem Verzeichnis gesammelt und entsprechen den Überschriftenblöcken "代码清单 N-M" (Listing N-M) im Manuskript.

### Laufzeitumgebung

```bash
# Laufzeitumgebung: Claude Code CLI und Python 3.10+ erforderlich (der RPG-Fall ist nur mit der Standardbibliothek implementiert, ohne Fremdabhängigkeiten); zunächst prüfen, ob beides verfügbar ist
claude --version
python3 --version
# Ein einzelnes Bash-Listing ausführen (Beispiel: Kapitel 1 »Claude Code nativ installieren«)
bash "src/代码清单1-3_ 原生安装Claude Code.sh"
# Ein Python-Listing ausführen: in das Text-Adventure-RPG-Projekt (text-adventure-rpg) wechseln, installieren und dann starten
cd text-adventure-rpg
pip install -e .
text-rpg
```

### Verzeichnisstruktur

```
src/
├── 代码清单1-* … 代码清单20-*   # Kapitel 1-20, insgesamt 166 Listing-Dateien (Benennung „代码清单N-M_ 描述.扩展名“, d. h. ListingN-M_description.ext)
└── extracted_code_manifest.json   # Index aller Listings (title/lang/chapter_file/line/extracted_file/source)
```
