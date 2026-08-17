import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from secretscan.patterns import scan_line


def test_detects_aws_access_key():
    matches = scan_line('aws_key = "AKIAIOSFODNN7EXAMPLE"')
    assert "AWS Access Key ID" in matches


def test_detects_github_pat():
    matches = scan_line('token = "ghp_1234567890abcdef1234567890abcdef1234"')
    assert "GitHub Personal Access Token" in matches


def test_detects_private_key_header():
    matches = scan_line("-----BEGIN RSA PRIVATE KEY-----")
    assert "Private Key Header" in matches


def test_detects_generic_password():
    matches = scan_line('password = "SuperSecreto123"')
    assert "Generic Password (asignación)" in matches


def test_detects_db_connection_string():
    matches = scan_line("mongodb+srv://user:mypassword@cluster0.mongodb.net/db")
    assert "Database Connection String" in matches


def test_ignores_normal_code():
    matches = scan_line("def calculate_total(a, b):")
    assert matches == []


def test_ignores_short_placeholder():
    matches = scan_line('api_key = "xxx"')
    assert matches == []
