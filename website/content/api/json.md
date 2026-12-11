# JSON
## class Json
A value type. Reading never throws: a missing key or wrong type gives null or your fallback.

| Group | Members |
|---|---|
| Create | `Json{{"k", v}}`, `Json::array(items)`, `Json::object()`, `Json::parse(text)` |
| Type | `type()`, `is_null`, `is_bool`, `is_number`, `is_string`, `is_array`, `is_object` |
| Read | `as_bool`, `as_int`, `as_double`, `as_string` (each takes a fallback) |
| Access | `size()`, `contains(key)`, `operator[]`, `items()`, `members()` |
| Change | `operator[]`, `push_back(item)` |
| Write | `dump(indent = -1)` |

## enum class Json::Type
`null`, `boolean`, `integer`, `real`, `string`, `array`, `object`

## Notes
`parse` throws `std::invalid_argument`. Object keys are kept sorted. Strings are not checked for valid UTF-8.
