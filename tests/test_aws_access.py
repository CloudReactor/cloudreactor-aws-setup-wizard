from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import Mock

from botocore.exceptions import NoCredentialsError

from cloudreactor_aws_setup_wizard.wizard import Wizard


class ValidateAwsAccessTest(TestCase):
    def setUp(self):
        self.wizard = Mock(spec=Wizard)
        self.sts = self.wizard.make_boto_client.return_value
        self.output = StringIO()

    def test_missing_credentials(self):
        self.sts.get_caller_identity.side_effect = NoCredentialsError()
        with redirect_stdout(self.output):
            self.assertIsNone(Wizard.validate_aws_access(self.wizard))
        self.assertIn("No AWS credentials", self.output.getvalue())
        self.assertIn("AWS_PROFILE", self.output.getvalue())
        self.assertIsNone(self.wizard.aws_account_id)
        self.wizard.save.assert_called_once_with()

    def test_other_errors_keep_the_existing_message(self):
        self.sts.get_caller_identity.side_effect = RuntimeError()
        with self.assertLogs(level="WARNING"), redirect_stdout(self.output):
            self.assertIsNone(Wizard.validate_aws_access(self.wizard))
        self.assertIn("Failed to fetch", self.output.getvalue())
        self.assertNotIn("No AWS credentials", self.output.getvalue())

    def test_valid_credentials(self):
        self.sts.get_caller_identity.return_value = {"Account": "123456789012"}
        with redirect_stdout(self.output):
            self.assertEqual(Wizard.validate_aws_access(self.wizard), "123456789012")
        self.assertIn("are valid", self.output.getvalue())
