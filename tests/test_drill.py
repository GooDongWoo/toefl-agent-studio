import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import scripts.drill as drill_mod
from scripts.drill import (
    mask_word_in_sentence,
    count_response_words,
    record_missed_vocab,
    create_session_file,
    load_weakness_log,
    record_correct_vocab,
    mark_day_completed,
    select_daily_vocab,
    evaluate_word_count,
    select_next_writing_prompt,
    record_writing_result,
)


class TestDrillCLI(unittest.TestCase):
    def test_mask_word_in_sentence_short_and_long(self):
        s1 = "The results were ambiguous and hard to read."
        self.assertEqual(
            mask_word_in_sentence(s1, "ambiguous"),
            "The results were amb______ and hard to read.",
        )
        s2 = "The author seems to imply that the theory is flawed."
        self.assertEqual(
            mask_word_in_sentence(s2, "imply"),
            "The author seems to im___ that the theory is flawed.",
        )

    def test_count_response_words(self):
        sample_md = (
            "# Session\n\n"
            "## 📋 Prompt\nWrite an email.\n\n"
            "## ✍️ My Response\n"
            "Dear Professor Smith, I am writing to request an extension on my paper.\n\n"
            "## 📊 AI Evaluation\nPending.\n"
        )
        self.assertEqual(count_response_words(sample_md), 13)

    def test_record_missed_vocab_creates_and_increments(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "my_weakness_log.json"
            data1 = record_missed_vocab(log_path, "assuage", "완화하다", "2026-11-09")
            self.assertEqual(data1["missed_vocab"][0]["error_count"], 1)
            data2 = record_missed_vocab(log_path, "assuage", "완화하다", "2026-11-09")
            self.assertEqual(data2["missed_vocab"][0]["error_count"], 2)

    def test_create_session_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            session_dir = Path(tmpdir)
            prompt = {
                "id": "email_01",
                "title": "Missed Quiz",
                "scenario": "You missed class.",
                "recipient": "Prof. Lee",
                "subject": "Absence",
                "bullet_points": ["Explain why", "Ask for makeup", "Ask for notes"],
            }
            out_path = create_session_file(session_dir, "email", prompt, "2026-11-09 14:00:00")
            self.assertTrue(out_path.exists())
            content = out_path.read_text(encoding="utf-8")
            self.assertIn("## ✍️ My Response", content)
            self.assertIn("Prof. Lee", content)

    def test_load_weakness_log_backward_compatible_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "my_weakness_log.json"
            legacy = {
                "missed_vocab": [
                    {
                        "word": "assuage",
                        "meaning_ko": "완화하다",
                        "error_count": 2,
                        "last_missed": "2026-11-09",
                    }
                ],
                "expression_upgrades": [],
            }
            log_path.write_text(json.dumps(legacy), encoding="utf-8")
            loaded = load_weakness_log(log_path)
            self.assertEqual(loaded["vocab_progress"]["current_day"], 1)
            self.assertEqual(loaded["vocab_progress"]["completed_days"], [])
            self.assertIsNone(loaded["vocab_progress"]["last_studied"])
            self.assertEqual(loaded["missed_vocab"][0]["streak"], 0)
            self.assertFalse(loaded["missed_vocab"][0]["mastered"])
            self.assertEqual(loaded["missed_vocab"][0]["section"], "")

    def test_record_correct_vocab_graduates_at_two_and_missed_resets(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "my_weakness_log.json"
            record_missed_vocab(log_path, "assuage", "완화하다", "2026-11-20", section="band6")

            d1 = record_correct_vocab(log_path, "assuage")
            self.assertEqual(d1["missed_vocab"][0]["streak"], 1)
            self.assertFalse(d1["missed_vocab"][0]["mastered"])

            d2 = record_correct_vocab(log_path, "assuage")
            self.assertEqual(d2["missed_vocab"][0]["streak"], 2)
            self.assertTrue(d2["missed_vocab"][0]["mastered"])

            # Missing a graduated word re-activates it and resets streak
            d3 = record_missed_vocab(log_path, "assuage", "완화하다", "2026-11-21", section="band6")
            self.assertEqual(d3["missed_vocab"][0]["error_count"], 2)
            self.assertEqual(d3["missed_vocab"][0]["streak"], 0)
            self.assertFalse(d3["missed_vocab"][0]["mastered"])
            self.assertEqual(d3["missed_vocab"][0]["section"], "band6")

    def test_mark_day_completed_advances_current_day(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "my_weakness_log.json"
            d1 = mark_day_completed(log_path, day=1, max_day=300, today_iso="2026-11-20")
            self.assertEqual(d1["vocab_progress"]["completed_days"], [1])
            self.assertEqual(d1["vocab_progress"]["current_day"], 2)
            self.assertEqual(d1["vocab_progress"]["last_studied"], "2026-11-20")

            # Completing day 3 while day 2 is uncompleted keeps current_day at 2
            d2 = mark_day_completed(log_path, day=3, max_day=300, today_iso="2026-11-20")
            self.assertEqual(d2["vocab_progress"]["completed_days"], [1, 3])
            self.assertEqual(d2["vocab_progress"]["current_day"], 2)

            # Completing day 2 advances current_day past 3 to 4
            d3 = mark_day_completed(log_path, day=2, max_day=300, today_iso="2026-11-21")
            self.assertEqual(d3["vocab_progress"]["completed_days"], [1, 2, 3])
            self.assertEqual(d3["vocab_progress"]["current_day"], 4)

    def _sample_vocab_bank(self):
        items = []
        sections = ["core", "band5", "band6"]
        for day in range(1, 4):
            for idx in range(20):
                sec = sections[idx % 3]
                word = f"wordd{day}i{idx:02d}"
                items.append(
                    {
                        "id": f"day{day:03d}_{idx+1:03d}",
                        "day": day,
                        "section": sec,
                        "word": word,
                        "pos": "noun",
                        "meaning_ko": f"뜻_{word}",
                        "synonyms": ["synA", "synB"],
                        "example": f"Academic research uses {word} in experiments.",
                        "collocations": [f"use {word}", f"{word} analysis"],
                    }
                )
        return items

    def test_select_daily_vocab_mixed_day_and_capped_review(self):
        vocab = self._sample_vocab_bank()
        log_data = {
            "missed_vocab": [
                # Day 1 word overlaps with fresh Day 1 -> must be excluded from Day 1 review
                {"word": "wordd1i00", "meaning_ko": "뜻", "section": "core", "error_count": 9, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
                # Graduated word -> excluded
                {"word": "wordd3i01", "meaning_ko": "뜻", "section": "band5", "error_count": 8, "last_missed": "2026-11-19", "streak": 2, "mastered": True},
                # 6 active non-overlapping review words -> capped at max_review=5 sorted by error_count desc
                {"word": "wordd2i00", "meaning_ko": "뜻", "section": "core", "error_count": 1, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
                {"word": "wordd2i01", "meaning_ko": "뜻", "section": "band5", "error_count": 6, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
                {"word": "wordd2i02", "meaning_ko": "뜻", "section": "band6", "error_count": 5, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
                {"word": "wordd2i03", "meaning_ko": "뜻", "section": "core", "error_count": 4, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
                {"word": "wordd2i04", "meaning_ko": "뜻", "section": "band5", "error_count": 3, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
                {"word": "wordd2i05", "meaning_ko": "뜻", "section": "band6", "error_count": 2, "last_missed": "2026-11-19", "streak": 0, "mastered": False},
            ],
            "expression_upgrades": [],
            "vocab_progress": {"current_day": 1, "completed_days": [], "last_studied": None},
        }
        bundle = select_daily_vocab(vocab, log_data, count=20, max_review=5)
        self.assertEqual(bundle["day"], 1)
        self.assertEqual(bundle["max_day"], 3)
        self.assertEqual(len(bundle["fresh_items"]), 20)
        # Fresh items ordered core -> band5 -> band6
        fresh_sections = [x["section"] for x in bundle["fresh_items"]]
        self.assertEqual(fresh_sections, sorted(fresh_sections, key=["core", "band5", "band6"].index))
        self.assertEqual(len(bundle["review_items"]), 5)
        self.assertEqual([x["word"] for x in bundle["review_items"]], ["wordd2i01", "wordd2i02", "wordd2i03", "wordd2i04", "wordd2i05"])
        self.assertIn("___", bundle["fresh_items"][0]["masked_example"])

    def test_select_daily_vocab_section_filter_respects_current_day(self):
        vocab = self._sample_vocab_bank()
        log_data = {
            "missed_vocab": [],
            "expression_upgrades": [],
            "vocab_progress": {"current_day": 2, "completed_days": [1], "last_studied": "2026-11-19"},
        }
        bundle = select_daily_vocab(vocab, log_data, section="band6", count=10, include_review=False)
        self.assertEqual(len(bundle["fresh_items"]), 10)
        self.assertTrue(all(x["section"] == "band6" for x in bundle["fresh_items"]))
        self.assertTrue(all(x["day"] >= 2 for x in bundle["fresh_items"]))

    def test_cli_today_json_and_record_vocab_and_stats(self):
        vocab = self._sample_vocab_bank()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            seed_path = tmp / "vocab_seed.json"
            log_path = tmp / "my_weakness_log.json"
            sessions_dir = tmp / "sessions"
            sessions_dir.mkdir()
            seed_path.write_text(json.dumps(vocab), encoding="utf-8")

            with (
                mock.patch.object(drill_mod, "VOCAB_SEED_PATH", seed_path),
                mock.patch.object(drill_mod, "WEAKNESS_LOG_PATH", log_path),
                mock.patch.object(drill_mod, "SESSIONS_DIR", sessions_dir),
            ):
                parser = drill_mod.build_parser()

                # 1. today --json
                buf = io.StringIO()
                with redirect_stdout(buf):
                    args = parser.parse_args(["today", "--json"])
                    drill_mod.cmd_today(args)
                payload = json.loads(buf.getvalue())
                self.assertEqual(payload["day"], 1)
                self.assertEqual(len(payload["fresh_items"]), 20)
                self.assertEqual(payload["counts"]["fresh"], 20)

                # 2. record-vocab missed + complete-day 1
                args_rec = parser.parse_args(
                    ["record-vocab", "--missed", "wordd1i00", "--complete-day", "1"]
                )
                with redirect_stdout(io.StringIO()):
                    drill_mod.cmd_record_vocab(args_rec)

                saved = load_weakness_log(log_path)
                self.assertEqual(saved["vocab_progress"]["current_day"], 2)
                self.assertEqual(saved["vocab_progress"]["completed_days"], [1])
                self.assertEqual(saved["missed_vocab"][0]["word"], "wordd1i00")
                self.assertEqual(saved["missed_vocab"][0]["section"], "core")
                self.assertEqual(saved["missed_vocab"][0]["meaning_ko"], "뜻_wordd1i00")

                # 3. passed twice graduates the word
                for _ in range(2):
                    args_pass = parser.parse_args(["record-vocab", "--passed", "wordd1i00"])
                    with redirect_stdout(io.StringIO()):
                        drill_mod.cmd_record_vocab(args_pass)
                saved2 = load_weakness_log(log_path)
                self.assertTrue(saved2["missed_vocab"][0]["mastered"])

                # 4. stats renders progress
                stats_buf = io.StringIO()
                with redirect_stdout(stats_buf):
                    drill_mod.cmd_stats(parser.parse_args(["stats"]))
                stats_out = stats_buf.getvalue()
                self.assertIn("Day 2 / 3", stats_out)
                self.assertIn("Graduated (Mastered): 1", stats_out)

    def test_cli_ctest_modes_and_interactive(self):
        vocab = self._sample_vocab_bank()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            seed_path = tmp / "vocab_seed.json"
            log_path = tmp / "my_weakness_log.json"
            seed_path.write_text(json.dumps(vocab), encoding="utf-8")

            with (
                mock.patch.object(drill_mod, "VOCAB_SEED_PATH", seed_path),
                mock.patch.object(drill_mod, "WEAKNESS_LOG_PATH", log_path),
            ):
                parser = drill_mod.build_parser()

                # Default --count 20 with --json
                buf = io.StringIO()
                with redirect_stdout(buf):
                    args = parser.parse_args(["ctest", "--json"])
                    drill_mod.cmd_ctest(args)
                payload = json.loads(buf.getvalue())
                self.assertEqual(payload["mode"], "Day 1")
                self.assertEqual(len(payload["items"]), 20)

                # --section and --no-review
                buf_sec = io.StringIO()
                with redirect_stdout(buf_sec):
                    args_sec = parser.parse_args(["ctest", "--section", "band5", "--count", "3", "--no-review", "--json"])
                    drill_mod.cmd_ctest(args_sec)
                payload_sec = json.loads(buf_sec.getvalue())
                self.assertEqual(len(payload_sec["items"]), 3)
                self.assertTrue(all(x["section"] == "band5" for x in payload_sec["items"]))

                # --interactive marks day completed and logs missed word
                answers = iter(["wrong"] + [x["word"] for x in payload["items"][1:]])
                with (
                    mock.patch("builtins.input", side_effect=lambda _: next(answers)),
                    redirect_stdout(io.StringIO()),
                ):
                    drill_mod.cmd_ctest(parser.parse_args(["ctest", "--interactive"]))
                saved = load_weakness_log(log_path)
                self.assertEqual(saved["vocab_progress"]["completed_days"], [1])
                self.assertEqual(saved["vocab_progress"]["current_day"], 2)
                self.assertEqual(len(saved["missed_vocab"]), 1)

                # --review --json surfaces only active review word
                buf_rev = io.StringIO()
                with redirect_stdout(buf_rev):
                    drill_mod.cmd_ctest(parser.parse_args(["ctest", "--review", "--json"]))
                payload_rev = json.loads(buf_rev.getvalue())
                self.assertEqual(payload_rev["mode"], "Active Review Only")
                self.assertEqual(len(payload_rev["items"]), 1)
                self.assertTrue(payload_rev["items"][0]["is_review"])

    def _sample_prompt_bank(self):
        return {
            "write_an_email": [
                {
                    "id": "email_001",
                    "domain": "academic",
                    "register": "formal",
                    "title": "Extension Request",
                    "scenario": "Lab failed.",
                    "recipient": "Prof. A",
                    "subject": "Extension",
                    "bullet_points": ["B1", "B2", "B3"],
                    "sample_answer": "Dear Prof. A, sample email answer one.",
                },
                {
                    "id": "email_002",
                    "domain": "workplace_internship",
                    "register": "semi-formal",
                    "title": "Sprint Demo",
                    "scenario": "Move demo.",
                    "recipient": "Alex",
                    "subject": "Demo Time",
                    "bullet_points": ["B1", "B2", "B3"],
                    "sample_answer": "Hi Alex, sample email answer two.",
                },
            ],
            "academic_discussion": [
                {
                    "id": "acad_001",
                    "domain": "tech_ai",
                    "course": "CS Ethics",
                    "professor_question": "Should AI be regulated?",
                    "student_a": {"name": "Mia", "stance": "Yes."},
                    "student_b": {"name": "Liam", "stance": "No."},
                    "sample_answer": "While Mia raises valid points, sample discussion answer.",
                },
                {
                    "id": "acad_002",
                    "domain": "education",
                    "course": "Education Policy",
                    "professor_question": "Should exams be open-book?",
                    "student_a": {"name": "Noah", "stance": "Yes."},
                    "student_b": {"name": "Eva", "stance": "No."},
                    "sample_answer": "I agree with Noah because sample discussion two.",
                },
            ],
            "build_a_sentence": [
                {
                    "id": "sentence_001",
                    "context_sentence": "Urban green spaces reduce heat.",
                    "scrambled_chunks": ["reduce heat.", "Urban green spaces"],
                    "answer": "Urban green spaces reduce heat.",
                }
            ],
        }

    def test_load_weakness_log_includes_writing_progress_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "my_weakness_log.json"
            log_path.write_text(json.dumps({"missed_vocab": [], "expression_upgrades": []}), encoding="utf-8")
            loaded = load_weakness_log(log_path)
            wp = loaded["writing_progress"]
            self.assertEqual(wp["completed_ids"]["write_an_email"], [])
            self.assertEqual(wp["completed_ids"]["academic_discussion"], [])
            self.assertEqual(wp["history"], [])
            self.assertIsNone(wp["last_practiced"])

    def test_select_next_writing_prompt_anti_spoiler_progression_and_domain(self):
        bank = self._sample_prompt_bank()
        log_data = load_weakness_log(Path(tempfile.gettempdir()) / "nonexistent_writing_log.json")

        # 1. Default omits sample_answer and returns first unseen
        res1 = select_next_writing_prompt(bank, log_data, "email")
        self.assertEqual(res1["prompt"]["id"], "email_001")
        self.assertNotIn("sample_answer", res1["prompt"])
        self.assertEqual(res1["progress"]["completed_count"], 0)
        self.assertEqual(res1["progress"]["total_count"], 2)
        self.assertEqual(res1["progress"]["prompt_number"], 1)
        self.assertFalse(res1["progress"]["all_completed"])

        # 2. Marking email_001 completed advances to email_002
        log_data["writing_progress"]["completed_ids"]["write_an_email"] = ["email_001"]
        res2 = select_next_writing_prompt(bank, log_data, "email")
        self.assertEqual(res2["prompt"]["id"], "email_002")
        self.assertEqual(res2["progress"]["prompt_number"], 2)

        # 3. Domain filter selects matching prompt
        res_dom = select_next_writing_prompt(bank, log_data, "discussion", domain="education")
        self.assertEqual(res_dom["prompt"]["id"], "acad_002")

        # 4. include_sample=True returns sample_answer for Turn 2 grading
        res_sample = select_next_writing_prompt(
            bank, log_data, "email", prompt_id="email_001", include_sample=True
        )
        self.assertIn("sample_answer", res_sample["prompt"])

        # 5. Wrap-around when all prompts completed
        log_data["writing_progress"]["completed_ids"]["write_an_email"] = ["email_001", "email_002"]
        res_wrap = select_next_writing_prompt(bank, log_data, "email")
        self.assertTrue(res_wrap["progress"]["all_completed"])
        self.assertEqual(res_wrap["prompt"]["id"], "email_001")

    def test_record_writing_result_and_cli_commands_and_stats(self):
        bank = self._sample_prompt_bank()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            prompt_path = tmp / "prompt_bank.json"
            log_path = tmp / "my_weakness_log.json"
            sessions_dir = tmp / "sessions"
            sessions_dir.mkdir()
            prompt_path.write_text(json.dumps(bank), encoding="utf-8")

            with (
                mock.patch.object(drill_mod, "PROMPT_BANK_PATH", prompt_path),
                mock.patch.object(drill_mod, "WEAKNESS_LOG_PATH", log_path),
                mock.patch.object(drill_mod, "SESSIONS_DIR", sessions_dir),
            ):
                parser = drill_mod.build_parser()

                # writing-next --type email --json
                buf = io.StringIO()
                with redirect_stdout(buf):
                    drill_mod.cmd_writing_next(parser.parse_args(["writing-next", "--type", "email", "--json"]))
                payload = json.loads(buf.getvalue())
                self.assertEqual(payload["prompt"]["id"], "email_001")
                self.assertNotIn("sample_answer", payload["prompt"])

                # record-writing with upgrades
                upgrades = [
                    {
                        "my_draft": "I want to ask makeup quiz.",
                        "native_upgrade": "I would like to respectfully request a makeup quiz.",
                        "key_takeaway": "단수 가산명사 앞 관사 a 필수 + 격식 동사 request 사용",
                    }
                ]
                with redirect_stdout(io.StringIO()):
                    drill_mod.cmd_record_writing(
                        parser.parse_args(
                            [
                                "record-writing",
                                "--type",
                                "email",
                                "--id",
                                "email_001",
                                "--band",
                                "5.0",
                                "--words",
                                "115",
                                "--upgrades-json",
                                json.dumps(upgrades, ensure_ascii=False),
                            ]
                        )
                    )

                saved = load_weakness_log(log_path)
                self.assertEqual(saved["writing_progress"]["completed_ids"]["write_an_email"], ["email_001"])
                self.assertEqual(len(saved["writing_progress"]["history"]), 1)
                self.assertEqual(saved["writing_progress"]["history"][0]["band"], 5.0)
                self.assertEqual(len(saved["expression_upgrades"]), 1)
                self.assertEqual(saved["expression_upgrades"][0]["task_type"], "write_an_email")

                # stats includes Writing Progress section
                stats_buf = io.StringIO()
                with redirect_stdout(stats_buf):
                    drill_mod.cmd_stats(parser.parse_args(["stats"]))
                stats_out = stats_buf.getvalue()
                self.assertIn("[Writing Progress]", stats_out)
                self.assertIn("1 / 2", stats_out)
                self.assertIn("5.00", stats_out)

    def test_evaluate_word_count_and_sentence_no_spoiler(self):
        self.assertEqual(evaluate_word_count(75, "email")[0], "NEEDS_WORK")
        self.assertEqual(evaluate_word_count(110, "email")[0], "PASS")
        self.assertEqual(evaluate_word_count(150, "email")[0], "WARNING")
        self.assertEqual(evaluate_word_count(95, "discussion")[0], "NEEDS_WORK")
        self.assertEqual(evaluate_word_count(130, "discussion")[0], "PASS")

        with tempfile.TemporaryDirectory() as tmpdir:
            bank = self._sample_prompt_bank()
            out_path = create_session_file(
                Path(tmpdir), "sentence", bank["build_a_sentence"][0], "2026-12-08 09:00:00"
            )
            content = out_path.read_text(encoding="utf-8")
            self.assertNotIn("Urban green spaces reduce heat.", content)
            self.assertIn("Scrambled Chunks", content)

    def test_cmd_check_distinguishes_email_and_discussion_and_upgrades_file(self):
        bank = self._sample_prompt_bank()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            email_file = tmp / "2026-12-08_email_email_001.md"
            email_words = " ".join(["word"] * 85)
            email_file.write_text(
                f"# TOEFL Practice Session (email)\n\n## ✍️ My Response\n{email_words}\n",
                encoding="utf-8",
            )
            disc_file = tmp / "2026-12-08_discussion_acad_001.md"
            disc_words = " ".join(["word"] * 85)
            disc_file.write_text(
                f"# TOEFL Practice Session (discussion)\n\n## ✍️ My Response\n{disc_words}\n",
                encoding="utf-8",
            )
            parser = drill_mod.build_parser()

            buf_email = io.StringIO()
            with redirect_stdout(buf_email):
                drill_mod.cmd_check(parser.parse_args(["check", "--file", str(email_file)]))
            self.assertIn("[PASS]", buf_email.getvalue())

            buf_disc = io.StringIO()
            with redirect_stdout(buf_disc):
                drill_mod.cmd_check(parser.parse_args(["check", "--file", str(disc_file)]))
            self.assertIn("[NEEDS_WORK]", buf_disc.getvalue())

            # --upgrades-file and missing prompt_id exit 1
            prompt_path = tmp / "prompt_bank.json"
            log_path = tmp / "my_weakness_log.json"
            upgrades_path = tmp / "upgrades.json"
            prompt_path.write_text(json.dumps(bank), encoding="utf-8")
            upgrades_path.write_text(
                json.dumps(
                    [
                        {"my_draft": "a", "native_upgrade": "b", "key_takeaway": "c"},
                        {"my_draft": "d", "native_upgrade": "e", "key_takeaway": "f"},
                        {"my_draft": "g", "native_upgrade": "h", "key_takeaway": "i"},
                        {"my_draft": "j", "native_upgrade": "k", "key_takeaway": "l"},
                    ]
                ),
                encoding="utf-8",
            )
            with (
                mock.patch.object(drill_mod, "PROMPT_BANK_PATH", prompt_path),
                mock.patch.object(drill_mod, "WEAKNESS_LOG_PATH", log_path),
            ):
                with redirect_stdout(io.StringIO()):
                    drill_mod.cmd_record_writing(
                        parser.parse_args(
                            [
                                "record-writing",
                                "--type",
                                "discussion",
                                "--id",
                                "acad_001",
                                "--band",
                                "5.5",
                                "--words",
                                "135",
                                "--upgrades-file",
                                str(upgrades_path),
                            ]
                        )
                    )
                saved = load_weakness_log(log_path)
                # Capped at 3 upgrades per call
                self.assertEqual(len(saved["expression_upgrades"]), 3)
                self.assertEqual(saved["expression_upgrades"][0]["task_type"], "academic_discussion")

                with self.assertRaises(SystemExit) as cm, redirect_stdout(io.StringIO()):
                    drill_mod.cmd_writing_next(
                        parser.parse_args(["writing-next", "--type", "email", "--id", "email_999", "--json"])
                    )
                self.assertEqual(cm.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
