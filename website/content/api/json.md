# JSON
## class Json
값 타입입니다. 읽기는 예외를 던지지 않습니다. 키가 없거나 타입이 다르면 null이나 지정한 기본값을 줍니다.

| 분류 | 멤버 |
|---|---|
| 생성 | `Json{{"k", v}}`, `Json::array(items)`, `Json::object()`, `Json::parse(text)` |
| 타입 | `type()`, `is_null`, `is_bool`, `is_number`, `is_string`, `is_array`, `is_object` |
| 읽기 | `as_bool`, `as_int`, `as_double`, `as_string` (각각 기본값을 받음) |
| 접근 | `size()`, `contains(key)`, `operator[]`, `items()`, `members()` |
| 변경 | `operator[]`, `push_back(item)` |
| 출력 | `dump(indent = -1)` |

## enum class Json::Type
`null`, `boolean`, `integer`, `real`, `string`, `array`, `object`

## 참고
`parse`는 `std::invalid_argument`를 던집니다. 객체 키는 정렬된 상태로 보관됩니다. 문자열이 올바른 UTF-8인지는 검사하지 않습니다.
