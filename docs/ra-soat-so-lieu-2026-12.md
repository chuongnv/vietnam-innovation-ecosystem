# Rà soát số liệu toàn bản đồ, 12/2026

## Cách đếm

Mọi con số hiển thị trên trang chỉ đếm hồ sơ đang hoạt động (`LIVE` trong `tools/build.py`). Trước đây 44 hồ sơ `status: inactive` có nơi được đếm, có nơi không, nên cùng một trang ra hai số. Hồ sơ đã ngừng vẫn có trang riêng, vẫn nằm trong tệp tải về và lọc được trong danh bạ; `stats.json` có thêm `inactive` và `records`.

## Số hồ sơ theo loại

| Loại | Trước | Sau |
| --- | --- | --- |
| Startup | 696 | 655 |
| Viện, tổ chức KH&CN | 467 | 461 |
| Doanh nghiệp | 444 | 443 |
| Trường đại học, cao đẳng | 199 | 198 |
| Tổ chức hỗ trợ | 153 | 147 |
| Dự án sáng tạo | 102 | 102 |
| Đối tác quốc tế | 98 | 98 |
| Quỹ đầu tư | 85 | 80 |
| Cơ quan nhà nước | 41 | 33 |
| Chuyên gia | 41 | 41 |
| Không gian ĐMST | 21 | 24 |
| Vườn ươm | 20 | 22 |
| Tạp chí khoa học | 16 | 16 |
| Cộng đồng | 11 | 11 |
| Chương trình tăng tốc | 6 | 6 |
| **Tổng** | **2400** | **2337** |

Bảng đã tính cả hồ sơ `company-wiibike` được xóa trong PR #81.

## Hồ sơ gộp

Danh sách máy đọc được ở `data/merged-ids.csv`; đường dẫn cũ chuyển hướng 301 về hồ sơ còn lại. Riêng `government-vietnam` là tên bị cắt ("Vietnam", mô tả về tài chính xanh và FinTech) nên dẫn về VIFC-DN.

| `id` cũ | Thành |
| --- | --- |
| `government-da-nang-free-trade-zone` | `government-khu-thuong-mai-tu-do-da-nang` |
| `fund-hanoi-venture-chartered-fund` | `fund-quy-dau-tu-mao-hiem-thanh-pho-ha-noi` |
| `space-vybe-hoi-doanh-nghiep-tre-viet-nam-tai-chau-au` | `international-vybe` |
| `startup-firewatcher-ai` | `startup-sphere-ax-firewatcher` |
| `company-vn3t` | `startup-cong-ty-co-phan-cong-nghe-vn3t` |
| `startup-cong-ty-tnhh-truyen-thong-va-cong-nghe-ux` | `startup-ux-communication-and-technology` |
| `startup-mark-deler` | `company-mark-dealer-platform` |
| `research-trung-tam-khoi-nghiep-sang-tao` | `government-sihub` |
| `research-trung-tam-uom-tao-doanh-nghiep-cong-nghe-truong-dai-hoc-bach` | `incubator-trung-tam-uom-tao-doanh-nghiep-cong-nghe-truong-dai-hoc-bach` |
| `research-trung-tam-uom-tao-doanh-nghiep-nong-nghiep-cong-nghe-cao-ban` | `incubator-trung-tam-uom-tao-doanh-nghiep-cong-nghe-cao-ahbi` |
| `support-org-vien-ky-thuat-cong-nghe-cao-ntt-dai-hoc-nguyen-tat-thanh` | `research-vien-ky-thuat-cong-nghe-cao-ntt` |
| `research-trung-tam-ho-tro-thanh-nien-khoi-nghiep` | `support-org-bssc` |
| `support-org-vien-doi-moi-sang-tao-dai-hoc-kinh-te-tp-hcm-uii` | `research-vien-doi-moi-sang-tao-truong-dh-kinh-te` |
| `support-org-trung-tam-phat-trien-kh-cn-tre-thanh-doan-tp-hcm-tst` | `research-trung-tam-phat-trien-khoa-hoc-va-cong-nghe-tre` |
| `startup-du-an-cung-cap-trien-khai-san-pham-dich-vu-may-ban-hang-tu-d` | `startup-helios-vending` |
| `startup-gaian` | `startup-gaian-network` |
| `startup-vn-dashboard` | `startup-vn-dashboard-nen-tang-web-truc-quan-hoa-du-lieu-va-so-hoa` |
| `government-vietnam` | `government-vifc-dn` |

## Đổi loại

| Hồ sơ | Trước | Sau |
| --- | --- | --- |
| `company-cinec` | `company` | `support_org` |
| `international-bridgent` | `international` | `support_org` |
| `support-org-enouvo-space` | `support_org` | `space` |
| `support-org-iot-space` | `support_org` | `space` |
| `support-org-tiktak-co-working` | `support_org` | `space` |
| `support-org-trung-tam-uom-tao-khoi-nghiep-song-han-shi-songhan-incubator` | `support_org` | `incubator` |
| `support-org-ust-tower` | `support_org` | `space` |
| `government-viettel-digital` | `government` | `company` |
| `university-vien-duoc-lieu-bo-y-te` | `university` | `research` |
| `company-hoi-doanh-nhan-tre-tp-hcm` | `company` | `support_org` |
| `research-quy-phat-trien-khoa-hoc-va-cong-nghe` | `research` | `fund` |
| `research-trung-tam-khoi-nghiep-doi-moi-sang-tao-dai-hoc-quoc-gia-tp-h` | `research` | `support_org` |
| `research-vuon-uom-doanh-nghiep-cong-nghe-cao-khu-cong-nghe-cao` | `research` | `incubator` |
| `fund-openeden` | `fund` | `company` |
| `fund-singapore-fintech-association` | `fund` | `international` |
| `fund-stellar-foundation` | `fund` | `international` |
| `fund-totm-labs` | `fund` | `support_org` |
| `support-org-ab-inbev` | `support_org` | `company` |
| `fund-vietnam-private-capital-agency` | `fund` | `support_org` |

## Đổi địa phương

`region` là nơi đặt trụ sở, không phải nơi có hợp tác. Căn cứ: địa chỉ trong hồ sơ, website, hoặc trang tuyển sinh và hồ sơ quỹ tra ngày 30/12/2026.

| Hồ sơ | Trước | Sau |
| --- | --- | --- |
| `university-truong-cao-dang-ly-thai-to` | `ha-noi` | `bac-ninh` |
| `university-truong-dai-hoc-vo-truong-toan` | `ho-chi-minh` | `can-tho` |
| `startup-cong-nghe-rebo` | `ho-chi-minh` | `da-nang` |
| `university-truong-dai-hoc-phan-chau-trinh` | `viet-nam` | `da-nang` |
| `company-cmc` | `da-nang` | `ha-noi` |
| `company-infineon-technologies` | `ho-chi-minh` | `ha-noi` |
| `company-luatvietnam` | `da-nang` | `ha-noi` |
| `company-mobifone-digital-solution` | `da-nang` | `ha-noi` |
| `company-phenikaa-x` | `da-nang` | `ha-noi` |
| `company-viettel` | `da-nang` | `ha-noi` |
| `creator-un-habitat-vietnam` | `da-nang` | `ha-noi` |
| `fund-thinkzone-ventures` | `da-nang` | `ha-noi` |
| `startup-etelecom` | `ho-chi-minh` | `ha-noi` |
| `startup-finful` | `ho-chi-minh` | `ha-noi` |
| `startup-itr` | `ho-chi-minh` | `ha-noi` |
| `startup-shortdate` | `ho-chi-minh` | `ha-noi` |
| `startup-vi-hat-nang` | `ho-chi-minh` | `ha-noi` |
| `university-hoc-vien-khoa-hoc-cong-nghe-va-doi-moi-sang-tao` | `viet-nam` | `ha-noi` |
| `university-vien-duoc-lieu-bo-y-te` | `da-nang` | `ha-noi` |
| `company-saigon-postel-spt` | `da-nang` | `ho-chi-minh` |
| `fund-aiviet-venture` | `da-nang` | `ho-chi-minh` |
| `fund-do-ventures` | `da-nang` | `ho-chi-minh` |
| `fund-weangels-capital-ventures` | `da-nang` | `ho-chi-minh` |
| `support-org-trung-tam-ung-pho-su-co-an-toan-moi-truong-ese` | `viet-nam` | `ho-chi-minh` |
| `university-truong-dai-hoc-thai-binh-duong` | `ho-chi-minh` | `khanh-hoa` |
| `university-truong-dai-hoc-luong-the-vinh` | `ha-noi` | `ninh-binh` |
| `university-truong-dai-hoc-su-pham-ha-noi-2` | `ha-noi` | `phu-tho` |
| `company-farmtoglobal` | `viet-nam` | `quoc-te` |
| `company-le-emobility` | `viet-nam` | `quoc-te` |
| `fund-6igma-ventures` | `da-nang` | `quoc-te` |
| `fund-antler` | `da-nang` | `quoc-te` |
| `fund-azimut-group` | `da-nang` | `quoc-te` |
| `fund-daiwa-corporate-investment` | `da-nang` | `quoc-te` |
| `fund-genesia-ventures` | `da-nang` | `quoc-te` |
| `fund-jn-capital-growth-advisory` | `da-nang` | `quoc-te` |
| `fund-jungle-ventures` | `da-nang` | `quoc-te` |
| `fund-makara-capital` | `da-nang` | `quoc-te` |
| `fund-mexc-ventures` | `da-nang` | `quoc-te` |
| `fund-quest-ventures` | `da-nang` | `quoc-te` |
| `fund-trive` | `da-nang` | `quoc-te` |
| `fund-vertex-ventures` | `da-nang` | `quoc-te` |
| `international-aed` | `da-nang` | `quoc-te` |
| `international-dh-quoc-gia-kyungpook` | `da-nang` | `quoc-te` |
| `international-gift-city` | `da-nang` | `quoc-te` |
| `international-kawasaki-umi-tech-hub-yokohama` | `da-nang` | `quoc-te` |
| `international-manabu-hubs` | `da-nang` | `quoc-te` |
| `international-nvidia` | `da-nang` | `quoc-te` |
| `international-paris-europlace-mirova` | `da-nang` | `quoc-te` |
| `international-qualcomm` | `da-nang` | `quoc-te` |
| `international-solana-foundation` | `da-nang` | `quoc-te` |
| `international-sunwah` | `da-nang` | `quoc-te` |
| `international-swiss-ep` | `da-nang` | `quoc-te` |
| `international-vybe` | `da-nang` | `quoc-te` |
| `fund-genai-fund` | `da-nang` | `viet-nam` |
| `fund-quy-doi-moi-cong-nghe-quoc-gia-natif` | `da-nang` | `viet-nam` |
| `government-cuc-cong-nghe-so-va-tri-tue-nhan-tao-bo-kh-cn` | `da-nang` | `viet-nam` |

## Chưa xử lý, cần người biết rõ xác nhận

- Đang ghi Đà Nẵng nhưng chưa tìm được trụ sở: Crossfund, Founders Launchpad, Lean Ventures, Onetree Hill Ventures, Summit Capital, Lotte Ventures Vietnam, Kilsa Global, GIMA Group, THACO AGRI, MedCAT.
- Có thể trùng: Wavemaker Partners và Wavemaker Ventures; eTelecom và CS eTelecom; Công ty Grac và GRAC EPR Platform; LAB2LIFE và Viện Nghiên cứu Công nghệ Lab2life; Vườn ươm Khu Công nghệ cao và SHTP-IC; Avalanche Team1 và Team1 Vietnam.
- 172 hồ sơ có `region: viet-nam`, phần lớn vì chưa rõ tỉnh.
- Số viện, tổ chức KH&CN lệch về TP. Hồ Chí Minh vì mới có danh sách mở của thành phố này.
