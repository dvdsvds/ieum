# JSON
## class Json
값 타입입니다. 읽을 때는 예외를 던지지 않고, 키가 없거나 타입이 다르면 null이나 지정한 기본값을 돌려줍니다.

| 분류 | 멤버 |
|---|---|
| 생성 | `Json{{"k", v}}`, `Json::array(items)`, `Json::object()`, `Json::parse(text)` |
| 타입 확인 | `type()`, `is_null`, `is_bool`, `is_number`, `is_string`, `is_array`, `is_object` |
| 값 읽기 | `as_bool`, `as_int`, `as_double`, `as_string` (모두 기본값 지정 가능) |
| 접근 | `size()`, `contains(key)`, `operator[]`, `items()`, `members()` |
| 수정 | `operator[]`, `push_back(item)` |
| 직렬화 | `dump(indent = -1)` |

## enum class Json::Type
`null`, `boolean`, `integer`, `real`, `string`, `array`, `object`

## 참고
`parse`는 실패하면 `std::invalid_argument`를 던집니다. 객체 키는 정렬해서 저장하고, 문자열이 올바른 UTF-8인지는 검사하지 않습니다.
