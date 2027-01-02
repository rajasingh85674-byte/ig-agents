MANUAL_ONLY = True
AUTO_PUBLISH = False
AGENT_PUBLISH = False

REQUIRE_MANUAL_APPROVAL = True
REQUIRE_SHA256_VERIFICATION = True

DEFAULT_PRIVACY_STATUS = "private"


def validate_policy():
    assert MANUAL_ONLY is True
    assert AUTO_PUBLISH is False
    assert AGENT_PUBLISH is False

    assert REQUIRE_MANUAL_APPROVAL is True
    assert REQUIRE_SHA256_VERIFICATION is True

    assert DEFAULT_PRIVACY_STATUS == "private"
    return True
