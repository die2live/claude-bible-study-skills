# Claude Bible study skills

Three Claude skills for Bible study. Two prepare classes from lessons in inductive study manuals (Precept Upon Precept style), and one gathers commentary on passages and topics. All three work with the Romanian Bible in the Dumitru Cornilescu version (VDC).

| Skill | What you give it | What you get |
|---|---|---|
| [bible-lesson-analysis](bible-lesson-analysis/) | A lesson split into days (PDF or DOC/DOCX) | The lesson's theme, its subjects, the references for each subject and what they teach |
| [bible-lesson-teaching-plan](bible-lesson-teaching-plan/) | A lesson (PDF or DOCX) | A plan for the teacher: subject, study table and conclusions |
| [bible-commentary](bible-commentary/) | A verse, passage, chapter, topic or question | Commentary from Baptist authors and Matthew Henry, each with author and link |

The two lesson skills answer in the language of the lesson and stay doctrinally neutral: on contested matters they report what the text says and what the lesson asks, without taking a side the lesson does not take.

## bible-lesson-analysis

Reads all five days of a lesson and every passage it cites, works through the exercises with the inductive method (observation, interpretation, application), and reports:

- the **theme**, marked as stated in the lesson or inferred from it;
- the **subjects**, each covering a run of days;
- for each subject, the **Bible references** and the **conclusions**, each tied to its passages.

The result is an editable document, or a `.docx` file when no document tool is available.

Example requests: "Analyze this lesson", "analiza lecției", "tema și subiectele".

## bible-lesson-teaching-plan

Turns a lesson into a plan with three sections:

1. **Subject**: a short phrase, marked as stated or inferred.
2. **Lesson body**: a side-by-side table of 2 to 4 parts (one column if the lesson has a single topic), with passages, teaching points, and questions with answers.
3. **Conclusions**: a short summary, including the lesson's call to action if it makes one.

The result is Markdown, or a `.docx` or `.md` file on request.

Example requests: "Make a teaching plan for this lesson", "prepare a class from this".

## bible-commentary

Looks up what commentators say about a Bible reference, or about a question of doctrine or Christian life. Unlike the lesson skills, it takes a **Baptist perspective** and always **answers in Romanian**.

- **Sources:** Baptist authors first (John Gill, Alexander Maclaren, Charles H. Spurgeon, A. T. Robertson, John A. Broadus and others), plus Matthew Henry in every answer, marked as not Baptist. It also draws on cultural-historical and survey reference books when they fit.
- **For a reference:** the VDC text, its context, the comments, a short comparison and an application.
- **For a topic:** a short answer, the main passages, comments and opinions, where they agree and differ, and an application.
- **Verifiability:** every idea has an author and a link to a page opened during the conversation. Where Baptists disagree, both positions are shown.

It needs web access. For the verse text it reads a `ro_vdc.json` file if your Claude project has one (not included in this repository); otherwise it takes the text from a website and says which.

Example requests: "Ioan 3:16", "Efeseni 2:8-9", "Ce spune Biblia despre zeciuială?".

## Using the lesson skills together

Run the analysis first. It offers a teaching plan afterwards, which keeps the same theme and subjects as the plan's subject and parts. The plan allows at most four parts, so closely related subjects are grouped.

## Installation

### Lesson skills

Each `.skill` file is a ZIP archive holding the whole skill: instructions (`SKILL.md`), the lookup script and the Bible text.

- **Claude app (web or desktop):** upload the `.skill` file in the Skills settings.
- **Claude Code:** extract the archive into `~/.claude/skills/` (all your projects) or `.claude/skills/` (one project). For example, on macOS or Linux:

  ```bash
  unzip bible-lesson-analysis/bible-lesson-analysis.skill -d ~/.claude/skills/
  unzip bible-lesson-teaching-plan/bible-lesson-teaching-plan.skill -d ~/.claude/skills/
  ```

The lookup script needs Python 3 and no extra packages.

### bible-commentary

This skill is a single `SKILL.md` file and is not packaged.

- **Claude app:** compress the `bible-commentary` folder into a ZIP file and upload it in the Skills settings.
- **Claude Code:** copy the `bible-commentary` folder into `~/.claude/skills/` or `.claude/skills/`.

## Verse lookup

The lesson skills use a bundled script so that Bible text is never quoted from memory. You can also run it yourself from the repository root:

```bash
python bible-lesson-analysis/scripts/vdc_lookup.py "Geneza 1:27-28" "1 Corinteni 6:12-20"
python bible-lesson-analysis/scripts/vdc_lookup.py --list-books
```

It accepts a single verse (`Book C:V`), a range (`Book C:V-V2`), a range across chapters (`Book C:V-C2:V2`) or a whole chapter (`Book C`). Book names are matched without regard to case or diacritics, and common abbreviations work.

## Repository layout

```
bible-lesson-analysis/
  bible-lesson-analysis.skill       packaged skill
  scripts/vdc_lookup.py             verse lookup
  references/RomanianBible.xml      Romanian VDC text
bible-lesson-teaching-plan/
  (same structure)
bible-commentary/
  SKILL.md                          skill instructions
```

The lesson skills' `SKILL.md` files exist only inside the archives.

## Credits

The Bible file, `RomanianBible.xml`, comes from the [Beblia/Holy-Bible-XML-Format](https://github.com/Beblia/Holy-Bible-XML-Format) repository, which collects Bible translations in XML format. Thanks to its maintainers for making it available.

## Bible text copyright

The VDC text is © British and Foreign Bible Society and the Interconfessional Bible Society of Romania, 1924, 2014. It is not covered by any license for the rest of this repository. Check that you have permission before redistributing it.
