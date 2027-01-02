# Mô hình dữ liệu

Quy tắc chính xác nằm trong [`schema/actor.schema.json`](../schema/actor.schema.json). Tài liệu này giải thích ý nghĩa.

## Tác nhân (`data/<tỉnh>/actors/<id>.yaml`)

| Trường | Bắt buộc | Ý nghĩa |
| --- | --- | --- |
| `id` | có | Mã cố định, không đổi khi tổ chức đổi tên. Trùng tên tệp. |
| `name.vi`, `name.en` | `vi` | Tên tiếng Việt, tên tiếng Anh nếu có |
| `alt_names` | | Tên khác, tên cũ, cách viết khác; dùng để phát hiện trùng |
| `type` | có | `startup`, `creator`, `company`, `fund`, `incubator`, `accelerator`, `space`, `university`, `government`, `support_org`, `international`, `community`, `media`, `expert`, `research`, `journal` |
| `categories` | | Lĩnh vực hoặc phân loại chi tiết |
| `stage` | | Giai đoạn startup: `idea` … `mature` |
| `founded` | | Năm thành lập |
| `status` | | `active`, `inactive`, `unknown` |
| `contact_email`, `contact_phone` | | Email và số điện thoại chung của tổ chức. Không dùng email hay số di động của cá nhân |
| `website`, `linkedin` | | Trang chính thức |
| `address`, `coordinates` | | Địa chỉ; tọa độ `[kinh độ, vĩ độ]` để hiện trên bản đồ |
| `coordinates_source` | | Nguồn và độ chính xác của tọa độ, ví dụ `OpenStreetMap 11/2026, số nhà` |
| `description.vi`, `description.en` | | Mô tả tự viết, tối đa 400 ký tự |
| `region` | có | Tỉnh, thành theo 34 đơn vị hành chính cấp tỉnh sau sáp nhập 2025 (tỉnh cũ chỉ ghi trong `address`), viết không dấu, ví dụ `da-nang`, `can-tho`, `dong-nai`; danh sách trong `REGION_VI` của `tools/build.py`. Ngoài ra có `viet-nam` (cấp quốc gia hoặc chưa rõ tỉnh), `quoc-te` (nước ngoài) |
| `place` | | Mã đơn vị hành chính trong `places.yaml` |
| `verification.level` | có | `unverified`, `source_checked`, `org_confirmed`, `partner_verified` |
| `verification.date`, `verification.by` | | Ngày và người, đơn vị xác minh |
| `maintainer` | | `id` của tổ chức chịu trách nhiệm hồ sơ |
| `sources` | có | Nguồn thông tin |
| `source_url` | | Liên kết tới nguồn |
| `legacy_id` | | Mã trong bản thử nghiệm, để đối chiếu |

## Quan hệ (`relations.csv`)

`from, type, to, since, source`. Loại quan hệ: `incubated_by`, `accelerated_by`, `invested_by`, `mentored_by`, `co_organized`, `referred`, `funded_by`, `member_of`, `partner` (đối tác công nghệ, thương mại), `incubated_by` (startup được tổ chức đó ươm tạo, hỗ trợ; `since` là ngày vào chương trình), `part_of` (đơn vị trực thuộc, ví dụ trung tâm khởi nghiệp của một trường), `related` (chưa phân loại).

## Tham chiếu (`references.csv`, `mentions.csv`)

Bài viết chỉ lưu tiêu đề, ngày, liên kết và nguồn. `mentions.csv` nối bài viết với tác nhân được nhắc tới.

## Thêm tọa độ để hiện trên bản đồ

1. Mở [openstreetmap.org](https://www.openstreetmap.org), tìm đúng tòa nhà, bấm chuột phải và chọn “Hiển thị địa chỉ”. Thanh bên trái hiện vĩ độ và kinh độ.
2. Thêm vào hồ sơ, **kinh độ trước, vĩ độ sau**:

```yaml
coordinates:
- 108.219734
- 16.070912
coordinates_source: OpenStreetMap 11/2026, số nhà
```

Ba mức chính xác ghi ở cuối `coordinates_source`: `số nhà`, `đoạn đường` (suy từ số nhà lân cận) và `tên đường` (điểm giữa đoạn đường trong phường). Hai mức sau hiện trên bản đồ là vị trí gần đúng.

Để tìm tọa độ hàng loạt cho hồ sơ đã có địa chỉ ở TP.HCM, Hà Nội, Đà Nẵng, chạy `python3 tools/tim_toa_do.py`, thêm `--ghi` để ghi vào hồ sơ. Công cụ dùng dữ liệu mở của [Overture Maps](https://overturemaps.org), trong đó có OpenStreetMap; địa chỉ thiếu phường hoặc không đủ chứng cứ thì bỏ qua.

Tác nhân chưa có tọa độ nhưng có trường `place` sẽ hiện ở vị trí của phường, xã đó, nếu phường, xã đã có tọa độ trong `places.yaml`.

## Cơ hội (`opportunities.yaml`)

Quy tắc chính xác: [`schema/opportunity.schema.json`](../schema/opportunity.schema.json).

| Trường | Ý nghĩa |
| --- | --- |
| `type` | `call_for_applications`, `competition`, `demo_day`, `investor_matching`, `accelerator_program`, `buyer_matching`, `pilot_program` |
| `organizer`, `organizer_ids` | Tên đơn vị tổ chức; `id` của họ trong danh bạ nếu có |
| `opens`, `deadline`, `event_date` | Ngày mở nhận hồ sơ, hạn nộp, ngày diễn ra |
| `eligibility`, `benefits`, `funding` | Đối tượng, quyền lợi, số vốn hoặc giải thưởng công bố |
| `apply_url`, `primary_source` | Trang đăng ký và trang của đơn vị tổ chức; không dùng trang tổng hợp |
| `secondary_sources` | Bài viết liên quan trên trang tổng hợp, báo chí |
| `participants` | `id` các tác nhân được chọn, tham gia hoặc đoạt giải |
| `outcome` | Kết quả sau khi kết thúc: `applicants`, `finalists`, `selected`, `investors`, `deals`, `note`, `source` |

Trạng thái (đang nhận hồ sơ, sắp diễn ra, đã kết thúc) được tính tự động từ ngày khi dựng trang.

## Bài toán (`challenges.yaml`)

Hướng có nhu cầu thật mà thành phố hoặc doanh nghiệp đặt ra, để startup cân nhắc. Mỗi mục gồm `id`, `title` (vi, en), `summary` (vi, en), `source`. Đây không phải kêu gọi hồ sơ; khi có chương trình cụ thể, thêm vào `opportunities.yaml`.

## 30 bài toán lớn của Hà Nội (`data/ha-noi/bai-toan-lon.yaml`)

Danh mục theo QĐ 1193/QĐ-UBND, dựng trang `/30-bai-toan-ha-noi/` và mục "Bài toán lớn của Hà Nội có liên quan" trong hồ sơ. Mỗi bài toán gồm `n`, `group`, `title` (rút gọn), `products` (sản phẩm dự kiến), `goal`, `now` (chỉ ghi khi danh mục có số), `sectors`, `actors`. Mỗi tổ chức ghi `id` và `why`: năng lực đã có trong hồ sơ hoặc rõ từ tên trường chuyên ngành. Không ghép khi hồ sơ chưa nói rõ năng lực.

## Logo

Tệp `logos/<id>.webp`, 128 × 128 px, nền trong suốt. Logo là nhãn hiệu của chủ sở hữu, không thuộc giấy phép CC BY 4.0 (xem `logos/README.md`). Website tự hiện logo nếu có tệp trùng `id`.

## Lĩnh vực (`sectors`)

Tối đa 3 mã trong `schema/sectors.yaml`: `ai`, `fintech`, `web3`, `commerce`, `agrifood`, `health`, `edu`, `tourism`, `climate`, `deeptech`, `mobility`, `marketing`, `property`. Tổ chức tự chọn khi gửi biểu mẫu hoặc sửa hồ sơ. 468 hồ sơ hiện có được gán gợi ý ban đầu bằng `tools/suggest_sectors.py` (theo từ khóa trong phân loại và mô tả); đây chỉ là điểm khởi đầu, cần tổ chức xác nhận.

## Sự kiện (`data/<địa phương>/events.yaml`)

Mỗi sự kiện: `id`, `title`, `start`, `end` (YYYY-MM-DD), `venue`, `category` (capital, web3, ai, deeptech, founders, ecosystem, health), `organizer`, `organizer_ids` (tuỳ chọn), `partner_ids` (đơn vị đồng hành, tài trợ, không phải đơn vị tổ chức; tuỳ chọn), `url` (trang chính thức), `recurrence: annual` và `month` nếu diễn ra hằng năm, `summary`, `opportunity` (id cơ hội liên quan, tuỳ chọn), `source`. Trang `/su-kien/` hiển thị theo ngày (Sắp tới, Lịch thường niên, Đã qua); mỗi sự kiện có trang riêng và tệp lịch `.ics`.

## Chuyên gia (`type: expert`)

Hồ sơ cá nhân tự đăng ký công khai trên nền tảng của chính quyền (hiện là HOIP). Ghi tên, lĩnh vực, phần tự giới thiệu và đường dẫn hồ sơ gốc. Không ghi email, số điện thoại, địa chỉ cá nhân.

## Tạp chí khoa học (`type: journal`)

Tạp chí do viện, trường Việt Nam chủ quản hoặc đồng quản lý. Ghi cơ sở chỉ mục trong `categories` (`Scopus`, `Web of Science (ESCI)`, `Web of Science (SCIE)`), kèm nguồn. ISSN ghi trong `alt_names`. Không ghi chỉ số ảnh hưởng hay phân hạng vì thay đổi hằng năm. Nối với đơn vị chủ quản bằng quan hệ `part_of`; tạp chí chỉ đồng quản lý thì dùng `related`.

## Giới thiệu nguyên văn (`description_source`)

`text`, `source`, `url`, `accessed`: phần tự giới thiệu nguyên văn lấy từ nguồn bên thứ ba, để tra cứu và lọc. Không thuộc CC BY 4.0. Trường `description` vẫn là mô tả ngắn của bản đồ.

## Đường dẫn hồ sơ

`/startup/<tên>/` cho startup, `/chuyen-gia/<tên>/` cho chuyên gia, `/to-chuc/<tên>/` cho các loại còn lại; `<tên>` là `id` bỏ tiền tố loại (ví dụ `company-dat-bike` → `/startup/dat-bike/`). Đổi loại tác nhân sẽ đổi phần đầu đường dẫn nhưng `id` giữ nguyên. Đường dẫn cũ `/a/<id>/` chuyển hướng 301 qua tệp `_redirects` (Cloudflare Pages) và trang chuyển hướng dự phòng.

## Phân tích (`case_studies`) và vòng vốn (`funding_rounds`)

`case_studies`: `title`, `url`, `publisher`, `date`, `summary`, `points` (ý chính, viết lại), `metrics` (`label`, `value`, `note`). `funding_rounds`: `date` (YYYY-MM), `round`, `amount_usd`, `lead` và `investors` (id tác nhân), `source`. Quan hệ `invested_in` (quỹ → startup) trong `relations.csv` tạo mục "Danh mục đầu tư" trên trang nhà đầu tư.

## Tri thức nghiên cứu (`research`)

Dành cho nhóm nghiên cứu, viện, phòng thí nghiệm. Bắt buộc `as_of` (ngày lấy dữ liệu) và `source` (trang chính thức). Các phần tùy chọn: `stats` (`label`, `value`, `note`), `areas` (hướng nghiên cứu), `services` (dịch vụ, cách hợp tác với doanh nghiệp), `products` (`code`, `name`, `category`, `trl` 1–9, `summary`, `applications`, `ip`, `projects` là mã đề tài, `url`), `ip` (`number`, `kind`, `title`, `filed`, `accepted`, `decision`, `owner`, `project`), `projects` (`code`, `title`, `level`, `funder`, `years`, `lead`, `status` là `ongoing` hoặc `completed`, `products`), `publications` (`title`, `journal`, `year`, `doi` hoặc `url`, `rank`) kèm `publications_url` trỏ tới danh mục đầy đủ, `software` (`name`, `summary`, `url`). Trang hồ sơ hiện thành mục "Nghiên cứu khoa học". Thường chỉ ghi công bố tiêu biểu và để danh mục đầy đủ ở trang của đơn vị. Khi đơn vị công khai dữ liệu có cấu trúc, có thể nhập toàn bộ danh mục; mỗi công bố thêm các trường tùy chọn `authors`, `type`, `citations`, `open_access`, `own_affiliation` (`false` khi bài đứng tên đơn vị khác). Danh mục trên 20 bài hiện thành 10 bài trích dẫn nhiều nhất, rồi toàn bộ theo năm trong mục thu gọn. Ví dụ: `data/da-nang/actors/research-dn-ebr.yaml` (công bố tiêu biểu), `data/da-nang/actors/research-i-star.yaml` (toàn bộ 508 công bố, nhập bằng `tools/import_istar.py` từ API công khai của I-STAR Research Dashboard).

## Sự kiện thường niên năm sau (dự kiến)

Khi dựng trang, mỗi chuỗi sự kiện `recurrence: annual` lấy lần tổ chức gần nhất và tạo một bản "Dự kiến" cho năm sau (năm hiện tại + 1), cùng ngày tháng của lần gần nhất. Bản dự kiến hiện trong thẻ "Sắp tới", trên lịch và trang thành phố với nhãn "Dự kiến"; trang chi tiết ghi rõ ngày chưa được ban tổ chức công bố, có `noindex`, không có tệp lịch `.ics`, không có dữ liệu có cấu trúc `Event` và không nằm trong `events.json`. Khi có lịch chính thức, thêm sự kiện năm mới vào `events.yaml`: bản dự kiến tự biến mất.

## Ảnh khi chia sẻ link

Khi dựng trang, `tools/og.py` tạo ảnh 1200 × 630 (`site/og/<id>.jpg`) cho mỗi hồ sơ có logo hoặc ảnh đại diện: logo (hoặc ảnh tròn với chuyên gia), tên, loại, địa phương. Trang hồ sơ khai báo ảnh này trong `og:image`; hồ sơ không có logo dùng ảnh mặc định `assets/og-default.png`. Cần Pillow (đã thêm vào `requirements.txt`) và phông Be Vietnam Pro trong `web/fonts/` (giấy phép OFL).

## Diễn giả sự kiện (`speakers`)

Sự kiện có thể có `speakers`: danh sách `name`, `title`, `org`, `org_id` (nếu tổ chức có trong danh bạ) và `speakers_source`. Chỉ ghi họ tên, chức danh, đơn vị theo công bố của ban tổ chức; không tạo hồ sơ cá nhân, không lưu ảnh, liên hệ.
