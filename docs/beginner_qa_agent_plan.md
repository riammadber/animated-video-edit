# Beginner Video QA & AV-Sync Agent — Architecture Spec & Plan

## 1. Objective & Persona
একটি **স্বয়ংক্রিয় Beginner Reviewer Agent (`beginner-video-reviewer`)** তৈরি করা, যে প্রতিটি রেন্ডার করা ভিডিও (`output/*.mp4`) একজন একদম নতুন শিক্ষার্থীর (যে Neural Network, Calculus বা Python Autograd কিছুই আগে থেকে জানে না) চোখে পরীক্ষা করবে এবং দুটি মূল প্রশ্নের উত্তর দেবে:
1. **Audio-Visual Sync (ভয়েস ও ভিডিওর মিল):** ভয়েসওভারে ঠিক যে মুহূর্তে যে কথাটি বলা হচ্ছে, স্ক্রিনে কি ঠিক সেই দৃশ্য, কোড, হাইলাইট বক্স, ডায়াগ্রাম এবং সাবটাইটেল চলছে?
2. **Beginner Comprehension (নতুনরা বুঝতে পারছে কি না):** কোনো শব্দ, গণিত বা কোড কি ব্যাখ্যা ছাড়াই হঠাৎ সামনে চলে এসেছে? কোথায় একজন Beginner আটকে যাবে, এবং ঠিক কী বদলালে সে সহজেই বুঝে ফেলবে?

---

## 2. Why a Dedicated Harness Is Essential
একটি LLM সাব-এজেন্ট সরাসরি `.mp4` বাইনারি ফাইল প্লে করে শুনতে বা দেখতে পারে না। তাই `agent-harness-construction` নীতি অনুযায়ী এজেন্টের জন্য **Deterministic Observation Harness** (`tools/beginner_qa_probe.py`) তৈরি করা হচ্ছে:

```
Rendered MP4 + Voiceover + Timeline/Script
        │
        ▼  [tools/beginner_qa_probe.py]
  1. Media & Sync Check (ffprobe duration delta, volumedetect)
  2. Scene & Subtitle Frame Extraction (ffmpeg)
  3. Labeled 3x3 Contact Sheets (Pillow -> 2-3 images cover entire clip)
  4. AV Timeline Manifest (timeline_brief.md + manifest.json)
        │
        ▼  [Subagent: beginner-video-reviewer]
  • Contact sheets দেখে ভিজ্যুয়াল, ফন্ট, ওভারল্যাপ ও গ্রিন বক্স চেক করে
  • Manifest-এর টাইমস্ট্যাম্প মিলিয়ে Voice vs Visual Sync যাচাই করে
  • Beginner Persona-তে প্রতিটা সেকশন পড়ে বোঝার বাধা চিহ্নিত করে
        │
        ▼  [qa_reports/<video>_review.md]
  • Verdict: PASS / NEEDS_IMPROVEMENT
  • Exact Timestamp Table: "কি বুঝি নাই" + "কীভাবে Improve করবেন"
```

---

## 3. Continuous Quality Loop (সকল সেগমেন্টের জন্য)
প্রতিটি ভিডিও (`seg01` থেকে `seg15`) রেন্ডার হওয়ার পর অটোমেটিক লুপ চলবে:
1. **Render:** Remotion দিয়ে সেগমেন্ট MP4 রেন্ডার।
2. **Probe:** `beginner_qa_probe.py` চালিয়ে Contact Sheets + AV Manifest তৈরি।
3. **Beginner Review:** `beginner-video-reviewer` সাব-এজেন্ট দিয়ে নিরীক্ষা ও রিপোর্ট তৈরি।
4. **Gate:**
   * যদি Sync বা Comprehension স্কোর `< 8/10` হয় অথবা কোনো Critical issue থাকে → স্ক্রিপ্ট/টাইমলাইন/Manim/Remotion ফিক্স করে পুনরায় রেন্ডার ও রি-চেক।
   * স্কোর `>= 8/10` ও কোনো Critical issue না থাকলে → সেগমেন্ট **APPROVED**!

---

## 4. Workspace Structure & Boundaries
* `docs/beginner_qa_agent_plan.md` — আর্কিটেকচার স্পেক ও প্ল্যান
* `tools/beginner_qa_probe.py` — অটোমেটিক ফ্রেম, কন্টাক্ট শিট, অডিও ও ম্যানিফেস্ট জেনারেটর
* `.agents/skills/beginner-video-qa/SKILL.md` — ওয়ার্কস্পেস স্কিল (রিসার্চ ও রিভিউ প্রোটোকল)
* `qa_reports/` — প্রতিটি সেগমেন্টের রিভিউ রিপোর্ট

**Boundaries:**
* রিভিউয়ার এজেন্ট কখনোই মূল ভিডিও কোড (`studio/src/`, `code/`) পরিবর্তন করবে না—সে শুধু প্রমাণ-ভিত্তিক রিভিউ রিপোর্ট লিখবে যাতে মূল এডিটর এজেন্ট বা ইউজার নিখুঁতভাবে ফিক্স করতে পারেন।
* প্রতিটি ফিডব্যাকে অবশ্যই **নির্দিষ্ট টাইমস্ট্যাম্প (`MM:SS`)**, **সমস্যার ধরন (`SYNC` / `CLARITY` / `VISUAL`)**, এবং **সমাধানের সুনির্দিষ্ট প্রস্তাব** থাকতে হবে।
