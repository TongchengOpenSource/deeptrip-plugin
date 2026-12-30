# 参数和示例

日期仅供示例，实际请求使用用户需要的日期。下列详情示例的标识只演示字段格式，实际调用必须取自搜索结果。工具当前的完整输入结构可用 `python3 scripts/query.py --list` 查看。

## 机票

### flight_search

```json
{"toolQuery":"下周末上海飞北京的单程航班，优先上午直飞，比较价格","hasUserSpecificDate":true}
```

保留原始时间范围和偏好。用户未指定日期时设置 `hasUserSpecificDate` 为 `false`。查看 `items` 中的候选。国内、国际均为单程查询。

### flight_search_v2

```json
{"departureCity":{"cityName":"上海"},"arrivalCity":{"cityName":"北京"},"departDate":"2027-01-08","filter":{"onlyDirect":true}}
```

每个城市至少填名称或城市三字码之一。航班在 `result.trips`，列表跳转看 `links.touch`。可查当天至一年内的日期。

### flight_detail

```json
{"departureCity":{"cityName":"上海","airportCode":"PVG"},"arrivalCity":{"cityName":"北京","airportCode":"PKX"},"departDate":"2027-01-05","flightNo":"HO1257"}
```

国内航班从 `flight_search` 取所选航班号和两端机场。国际航班只传同一行程对应的 `tripId` 和 `flowId`，省略 `flightNo`，保留两端城市和日期。若 V2 返回的标识不完整，改用 `flight_search` 查找并核对同一行程。人数与搜索时一致，查看详情中的舱位、价格和退改限制。

## 酒店

### hotel_search

```json
{"country":"日本","region":"东京都","city":"东京","checkInDate":"","checkOutDate":"","hasUserSpecificDate":false,"positionKeyword":"上野站","preference":"安静，适合带孩子入住"}
```

用户未指定日期时两个日期传空字符串。用户提出时间要求时，换算日期并将 `hasUserSpecificDate` 设为 `true`。无额外偏好时传“无其他偏好”。查看 `items`。

### hotel_search_v2

```json
{"cityName":"杭州","inDate":"2027-01-08","outDate":"2027-01-09","highRate":600,"pageSize":5}
```

仅限国内酒店，城市用中文。离店日须晚于入住日。`Result.Hotels` 包含候选，`LowRate` 是参考起价。分页从 1 开始，每页 1 至 20 条。

### hotel_detail

```json
{"hotelId":"51201001","checkinDate":"2027-01-08","checkoutDate":"2027-01-09"}
```

取 `hotel_search_v2` 选定候选的 `HotelId`，以数字字符串传入。注意详情的日期字段拼写。按返回的酒店 ID 找到对应结果，查看其中的 `Result.Detail` 和 `Result.Rooms`。

## 火车票

### train_search

```json
{"toolQuery":"下周六上午苏州到上海的火车，直达优先，没有直达时比较中转时间","hasUserSpecificDate":true}
```

用于国内火车票，保留车站、时间范围和席别等偏好，查看 `items`。

### train_search_v2

```json
{"cityName":"苏州","toCityName":"上海","depDate":"2027-01-08","transferType":"direct"}
```

出发地与到达地可填中文城市名或车站名。出发日为北京时间当天至第 59 天。`transferType` 可取 `direct`、`transfer` 或 `all`，用户未要求中转或对比时用 `direct`。直达和中转分别查看 `trainList` 和 `transferList`。

## 景点门票

### site_search

```json
{"keyword":"拙政园","cityInfo":{"cityName":"苏州"}}
```

每次传一个关键词。`list` 包含候选，`list[].tickets` 包含票种和参考价。分别查看 `list[].redirectUrl` 和 `searchH5Url` 获取单项和列表入口。
