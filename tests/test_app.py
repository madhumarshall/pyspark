import unittest
from contextlib import redirect_stdout
from io import StringIO

from pyspark_catalog import GROUPS, group_map, topic_map, validate_catalog
from runManually import main, print_topic


class PySparkManualTests(unittest.TestCase):
    def test_catalog_is_complete_and_unique(self) -> None:
        validate_catalog()
        self.assertGreaterEqual(len(GROUPS), 10)
        self.assertGreaterEqual(len(topic_map()), 60)
        self.assertEqual(len(topic_map()), sum(len(group.topics) for group in GROUPS))

    def test_expected_groups_exist(self) -> None:
        expected = {
            "foundations", "dataframe-sql", "architecture", "storage-formats",
            "structured-streaming", "spark-ml", "testing-ops", "aws",
            "azure", "platforms", "production",
        }
        self.assertTrue(expected.issubset(group_map()))

    def test_cloud_and_vicinity_topics_are_present(self) -> None:
        topics = topic_map()
        for topic_id in (
            "aws-s3", "aws-emr", "aws-glue", "azure-adls",
            "azure-databricks", "microsoft-fabric", "delta-lake",
            "iceberg", "spark-connect", "mlflow",
        ):
            self.assertIn(topic_id, topics)

    def test_python_examples_compile(self) -> None:
        for item in topic_map().values():
            if item.example_language == "python":
                compile(item.example, f"<{item.topic_id}>", "exec")

    def test_topic_ids_are_lowercase_stable_keys(self) -> None:
        for topic_id in topic_map():
            self.assertRegex(topic_id, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    def test_list_is_noninteractive_and_includes_cloud_topics(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--list"]), 0)
        text = output.getvalue()
        self.assertIn("[aws]", text)
        self.assertIn("[azure]", text)
        self.assertIn("Delta Lake", text)

    def test_direct_topic_prints_usage_and_safety(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--topic", "spark-session"]), 0)
        text = output.getvalue()
        self.assertIn("What it is:", text)
        self.assertIn("When to use it:", text)
        self.assertIn("How to use it:", text)
        self.assertIn("Safety/cautions:", text)

    def test_unknown_topic_returns_usage_error(self) -> None:
        self.assertEqual(main(["--topic", "not-a-topic"]), 2)

    def test_group_topic_mismatch_returns_error(self) -> None:
        self.assertEqual(main(["--group", "aws", "--topic", "spark-session"]), 2)

    def test_unknown_group_with_topic_returns_error(self) -> None:
        self.assertEqual(main(["--group", "missing", "--topic", "spark-session"]), 2)

    def test_copy_requires_topic(self) -> None:
        self.assertEqual(main(["--copy"]), 2)

    def test_print_topic_contains_source_and_example(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            print_topic(topic_map()["iceberg"])
        self.assertIn("Source:", output.getvalue())
        self.assertIn("Example (python, display only):", output.getvalue())


if __name__ == "__main__":
    unittest.main()
