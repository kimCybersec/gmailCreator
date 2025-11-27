import string
from unittest.mock import patch, MagicMock
import app2

# test_app2.py


def test_generatePassword_length_and_charset():
    for _ in range(10):
        pwd = app2.generatePassword()
        assert 10 <= len(pwd) <= 14
        allowed = set(string.ascii_letters + string.digits + "!@#$%^&*")
        assert all(c in allowed for c in pwd)

@patch("Auto_Gmail_Creator.app2.WebDriverWait")
def test_safe_type_success(mock_wait):
    mock_driver = MagicMock()
    mock_el = MagicMock()
    mock_wait.return_value.until.return_value = mock_el
    selectors = ["selector1", "selector2"]
    result = app2.safe_type(mock_driver, selectors, "text")
    assert result is True
    mock_el.clear.assert_called_once()
    mock_el.send_keys.assert_called_once_with("text")

@patch("Auto_Gmail_Creator.app2.WebDriverWait")
def test_safe_type_failure(mock_wait):
    mock_driver = MagicMock()
    mock_wait.return_value.until.side_effect = Exception("not found")
    selectors = ["selector1"]
    result = app2.safe_type(mock_driver, selectors, "text")
    assert result is False

@patch("Auto_Gmail_Creator.app2.WebDriverWait")
def test_safe_click_success(mock_wait):
    mock_driver = MagicMock()
    mock_el = MagicMock()
    mock_wait.return_value.until.return_value = mock_el
    selectors = ["selector1"]
    result = app2.safe_click(mock_driver, selectors)
    assert result is True
    mock_el.click.assert_called_once()

@patch("Auto_Gmail_Creator.app2.WebDriverWait")
def test_safe_click_failure(mock_wait):
    mock_driver = MagicMock()
    mock_wait.return_value.until.side_effect = Exception("not clickable")
    selectors = ["selector1"]
    result = app2.safe_click(mock_driver, selectors)
    assert result is False

@patch("Auto_Gmail_Creator.app2.WebDriverWait")
@patch("Auto_Gmail_Creator.app2.Select")
def test_safe_select_success(mock_select, mock_wait):
    mock_driver = MagicMock()
    mock_el = MagicMock()
    mock_wait.return_value.until.return_value = mock_el
    selectors = ["selector1"]
    result = app2.safe_select(mock_driver, selectors, "2")
    assert result is True
    mock_select.return_value.select_by_value.assert_called_once_with("2")

@patch("Auto_Gmail_Creator.app2.WebDriverWait")
@patch("Auto_Gmail_Creator.app2.Select")
def test_safe_select_failure(mock_select, mock_wait):
    mock_driver = MagicMock()
    mock_wait.return_value.until.side_effect = Exception("not found")
    selectors = ["selector1"]
    result = app2.safe_select(mock_driver, selectors, "2")
    assert result is False

@patch("Auto_Gmail_Creator.app2.ChromeDriverManager")
@patch("Auto_Gmail_Creator.app2.ChromeOptions")
@patch("Auto_Gmail_Creator.app2.webdriver")
def test_setDriver(mock_webdriver, mock_options, mock_manager):
    mock_options_inst = MagicMock()
    mock_options.return_value = mock_options_inst
    mock_manager().install.return_value = "chromedriver_path"
    mock_webdriver.Chrome.return_value = "driver"
    driver = app2.setDriver()
    assert driver == "driver"
    mock_webdriver.Chrome.assert_called()

@patch("Auto_Gmail_Creator.app2.setDriver")
@patch("Auto_Gmail_Creator.app2.safe_type")
@patch("Auto_Gmail_Creator.app2.safe_click")
@patch("Auto_Gmail_Creator.app2.safe_select")
@patch("Auto_Gmail_Creator.app2.generatePassword")
@patch("Auto_Gmail_Creator.app2.random")
@patch("Auto_Gmail_Creator.app2.open")
@patch("Auto_Gmail_Creator.app2.csv")
def test_main_flow(
    mock_csv, mock_open, mock_random, mock_generatePassword,
    mock_safe_select, mock_safe_click, mock_safe_type, mock_setDriver
):
    # Setup mocks
    mock_setDriver.return_value = MagicMock()
    mock_generatePassword.return_value = "password"
    mock_random.choice.side_effect = lambda x: x[0]
    mock_random.randint.side_effect = [1, 1, 1980, 1234]
    mock_csv.reader.side_effect = lambda f: [["John"], ["Doe"]]
    mock_open.side_effect = [MagicMock(), MagicMock(), MagicMock()]
    # Patch find_elements for username_warning and phone_number
    driver_mock = mock_setDriver.return_value
    driver_mock.find_elements.side_effect = lambda by, s: []
    # Run main
    app2.AUTO_GENERATE_NUMBER = 1
    app2.main()
    assert mock_setDriver.called
    assert mock_safe_type.called
    assert mock_safe_click.called
    assert mock_safe_select.called