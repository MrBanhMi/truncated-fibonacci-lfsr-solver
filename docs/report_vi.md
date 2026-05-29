
# 1. Giới thiệu

**Linear Feedback Shift Registers (LFSR)** là thành phần cốt lõi trong các thiết kế của **stream ciphers** hiện đại như ZUC, SNOW hay A5. Nhưng thay vì hoạt động trên trường nhị phân $\mathbb{F}_2$, các nghiên cứu gần đây tập trung vào LFSR trên vành số dư nguyên số $\mathbb{Z}/(m)$ (gọi là $\mathbb{Z}/(m)$-LFSR). 

Tuy nhiên, tính bảo mật của các hệ thống này sẽ bị đe dọa nếu kẻ tấn công biết được toàn bộ dãy đầu ra (Sequences). Thuật toán **Berlekamp-Massey** có thể dễ dàng giải quyết bài toán nếu biết toàn bộ dãy bit, vì vậy việc chỉ công khai một phần bit (truncated) được xem là một biện pháp đối phó hiệu quả. Câu hỏi then chốt đặt ra là: **Liệu một dãy $\mathbb{Z}/(m)$-LFSR bị cắt cụt có thực sự không thể dự đoán (unpredictable)?**.


## 1.1 LFSR

<u>**Định nghĩa**</u> (LFSR): Thanh ghi dịch phản hồi tuyến tính (LFSR) là một cơ chế tạo dãy giả ngẫu nhiên bằng cách dịch chuyển các phần tử trong thanh ghi và tính toán phần tử mới dựa trên tổ hợp tuyến tính của các trạng thái trước đó.

<u>**Công thức**</u>: Một thanh ghi dịch phản hồi tuyến tính (LFSR) bậc $n$ tạo ra một dãy số $\underline{a} = (a_i)_{i \ge 0}$, trong đó mỗi phần tử mới được xác định bởi tổ hợp tuyến tính của $n$ trạng thái liền trước đó. Hệ thức hồi quy tổng quát được biểu diễn như sau:

$$a_{i+n} = c_{n-1}a_{i+n-1} + c_{n-2}a_{i+n-2} + \dots + c_0a_i \hspace{5mm}(i=0,1,2,\dots)$$
Trong đó, các giá trị $c_0, c_1, \dots, c_{n-1}$ được gọi là các hệ số phản hồi (feedback coefficients) hoặc taps.

<u>**Ví dụ**</u>: Cho một LFSR trong trường $\mathbb{F}_2$ với bậc $n=3$, hệ số phản hồi $c_0=1, c_1=0, c_2=1$. Công thức hồi quy sẽ là:
$$a_{i+3} \equiv a_{i+2} + a_i \pmod{2}$$
Nếu trạng thái ban đầu là $(1, 0, 0)$ tức $a_0 = 1,a_1=0,a_2=0$ thì ta được một dãy $(a_i)$ như sau:
- **Với $i=0$:** $a_3 = a_2 + a_0 = 0 + 1 = \mathbf{1}$
    
- **Với $i=1$:** $a_4 = a_3 + a_1 = 1 + 0 = \mathbf{1}$
    
- **Với $i=2$:** $a_5 = a_4 + a_2 = 1 + 0 = \mathbf{1}$
    
- **Với $i=3$:** $a_6 = a_5 + a_3 = 1 + 1 = 2 \equiv \mathbf{0} \pmod{2}$
    
- **Với $i=4$:** $a_7 = a_6 + a_4 = 0 + 1 = \mathbf{1}$

- **Với $i=5$:** $a_8 = a_7 + a_5 = 1 + 1 = \mathbf{0}$

Ghép các giá trị lại, ta được dãy:

$$\mathbf{1, 0, 0, 1, 1, 1, 0, 1,0 \dots}$$
> Dãy này sẽ lặp lại sau mỗi $2^3 - 1 = 7$ phần tử.

---
## 1.2 $\mathbb{Z}/(m)$-LFSR

Mặc dù các LFSR truyền thống thường hoạt động trên trường nhị phân $\mathbb{F}_2$ ($m=2$), các nghiên cứu mật mã hiện đại (như trong ZUC) ưu tiên sử dụng LFSR trên vành số dư nguyên tử $\mathbb{Z}/(m)$. Sự chuyển dịch này mang lại hai lợi thế cốt lõi:

- **Tính phi tuyến ở mức độ bit:** Các dãy trên vành số dư duy trì tính tuyến tính ở mức độ vòng vành (ring-level), giúp kiểm soát tốt các tính chất như chu kỳ và phân phối phần tử. Tuy nhiên, chúng cũng thể hiện cấu trúc phi tuyến phong phú ở mức độ bit (bit-level).
    
- **Hiệu ứng Carry Effect:** Quá trình tính toán trên vành tạo ra các hiệu ứng nhớ, làm cho các bit đầu ra khó bị phá vỡ bởi các cuộc tấn công đại số thông thường so với LFSR nhị phân thuần túy.
    

<u>**Công thức**</u>:  Dãy $\underline{a}$ được gọi là một dãy hồi quy tuyến tính bậc $n$ trên vành $\mathbb{Z}/(m)$ nếu nó thỏa mãn hệ thức:

$$a_{i+n} \equiv c_{n-1}a_{i+n-1} + c_{n-2}a_{i+n-2} + \dots + c_0a_i \pmod{m}, \quad (i = 0, 1, 2, \dots)$$

Với các hệ số $c_j \in \mathbb{Z}/(m)$ không đồng thời bằng không.

<u>**Ví dụ**</u>: Xét một LFSR trên trường hữu hạn $\mathbb{F}_3$ với bậc $n=2$. Ta chọn các hệ số phản hồi là $c_1=2$ và $c_0=1$. Công thức hồi quy sẽ là:

$$a_{i+2} \equiv 2a_{i+1} + a_i \pmod{3}$$

Nếu trạng thái ban đầu là $(1, 0)$, tức $a_0 = 1, a_1 = 0$, ta có quá trình sinh dãy như sau:

- **Với $i=0$**: $a_2 \equiv 2a_1 + a_0 = 2(0) + 1 = \mathbf{1}$
    
- **Với $i=1$**: $a_3 \equiv 2a_2 + a_1 = 2(1) + 0 = \mathbf{2}$
    
- **Với $i=2$**: $a_4 \equiv 2a_3 + a_2 = 2(2) + 1 = 5 \equiv \mathbf{2} \pmod{3}$
    
- **Với $i=3$**: $a_5 \equiv 2a_4 + a_3 = 2(2) + 2 = 6 \equiv \mathbf{0} \pmod{3}$
    
- **Với $i=4$**: $a_6 \equiv 2a_5 + a_4 = 2(0) + 2 = \mathbf{2}$
    
- **Với $i=5$**: $a_7 \equiv 2a_6 + a_5 = 2(2) + 0 = 4 \equiv \mathbf{1} \pmod{3}$
    
- **Với $i=6$**: $a_8 \equiv 2a_7 + a_6 = 2(1) + 2 = 4 \equiv \mathbf{1} \pmod{3}$
    
- **Với $i=7$**: $a_9 \equiv 2a_8 + a_7 = 2(1) + 1 = 3 \equiv \mathbf{0} \pmod{3}$
    

Ghép các giá trị lại, ta được dãy số:

$$\mathbf{1, 0, 1, 2, 2, 0, 2, 1, 1, 0 \dots}$$

Dãy này sẽ bắt đầu lặp lại trạng thái ban đầu $(1, 0)$ sau mỗi $p^n - 1 = 3^2 - 1 = 8$ phần tử, nghĩa là chu kỳ của dãy đạt giá trị cực đại.

---
## 1.3 Fibonacci $\mathbb{Z}/(m)$-LFSR

### 1.3.1. Kiến trúc Fibonacci

Về mặt cấu tạo, một Fibonacci $\mathbb{Z}/(m)$-LFSR bậc $n$ bao gồm $n$ thanh ghi liên tiếp. Cơ chế hoạt động của nó dựa trên hai bước chính trong mỗi chu kỳ:

- **Dịch chuyển (Shift):** Tất cả giá trị trong các thanh ghi sẽ dịch chuyển sang vị trí kế tiếp (trái hoặc phải).
    
- **Phản hồi (Feedback):** Một giá trị mới được tính toán bằng hàm hồi quy tuyến tính (tổng các giá trị hiện tại nhân với hệ số phản hồi) và giá trị này được nạp vào **thanh ghi cuối cùng** ($x_{n-1}$).
    

![](images/1.png)


Từ kiến trúc Fibonacci trên, giả sử tại một thời điểm $i$ bất kỳ, $n$ thanh ghi từ $x_0$ đến $x_{n-1}$ đang lưu trữ $n$ giá trị liên tiếp của dãy số là $a_i, a_{i+1}, \dots, a_{i+n-1}$. Khi đó, kết quả của hàm phản hồi (feedback) chính là giá trị mới $a_{i+n}$ sẽ được nạp lại vào hệ thống ở chu kỳ kế tiếp, tuân theo hệ thức hồi quy tuyến tính:
$$a_{i+n} \equiv c_{n-1}a_{i+n-1} + c_{n-2}a_{i+n-2} + \dots + c_0a_i \pmod m$$

---
### 1.3.2. Đa thức đặc trưng (characteristic polynomial)


Khi một LFSR sinh ra dãy $a=(a_i)_{i\ge 0}$, các phần tử của dãy không xuất hiện ngẫu nhiên hoàn toàn mà được liên kết với nhau bởi một quan hệ truy hồi tuyến tính. Với LFSR bậc $n$, mỗi phần tử mới $a_{i+n}$ được tính từ $n$ phần tử đứng trước nó:
$$
a_{i+n}\equiv c_{n-1}a_{i+n-1}+c_{n-2}a_{i+n-2}+\cdots+c_0a_i \pmod m.
$$
Ở đây, các hệ số $c_0,c_1,\dots,c_{n-1}$ được gọi là **hệ số phản hồi** (feedback coefficients). Người ta gom toàn bộ các hệ số đó vào một đa thức duy nhất:
$$
f(x)=x^n-c_{n-1}x^{n-1}-c_{n-2}x^{n-2}-\cdots-c_0.
$$
Đa thức $f(x)$ được gọi là **đa thức đặc trưng** (*characteristic polynomial*) của dãy được sinh bởi LFSR đó. Đây là cách mô tả quy luật sinh dãy một cách cô đọng nhất bằng ngôn ngữ đại số. 


> Một điểm cần lưu ý là dạng viết
> $$f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0$$
> không phải là ngẫu nhiên. Các dấu “trừ” xuất hiện vì ta đang chuyển toàn bộ vế phải của hệ thức truy hồi sang cùng một phía:
> $$a_{i+n}\equiv c_{n-1}a_{i+n-1}+c_{n-2}a_{i+n-2}+\cdots+c_0a_i \pmod m.$$
>$$\Leftrightarrow a_{i+n}-c_{n-1}a_{i+n-1}-\cdots-c_0a_i\equiv 0 \pmod m$$

<u>**Ví dụ**</u>:  Trong thực tế thì thanh ghi điều khiển của **ZUC** là một Fibonacci $\mathbb Z/(2^{31}-1)$-LFSR bậc $16$, với đa thức đặc trưng là:

$$f(x)=x^{16}−(2^{15}x^{15}+2^{17}x^{13}+2^{21}x^{10}+2^{20}x^4+2^8+1)$$
Đây là một đa thức nguyên thủy (primitive polynomial), bất khả quy (irreducible) và dãy sinh ra có thể đạt chu kỳ cực đại (nếu trạng thái ban đầu (initial state) không được đồng dư với 0 modulo).

> Một trong những lý do đa thức đặc trưng quan trọng là vì nó liên hệ trực tiếp đến **chu kỳ** của dãy sinh ra. Do đó, sau khi giới thiệu qua đa thức đặc trưng, ta sẽ xét tiếp khái niệm chu kỳ và cách xác định chu kỳ của dãy.

---
### 1.3.3. Chu kỳ của Fibonacci $\mathbb{Z}/(m)$-LFSR

Chu kỳ của một dãy số $T$ là số nguyên dương nhỏ nhất thỏa mãn $a_{i+T} = a_i$ với mọi $i \ge 0$. Đối với Fibonacci $\mathbb{Z}/(m)$-LFSR, chu kỳ này phụ thuộc trực tiếp vào tính chất của đa thức đặc trưng $f(x)$ và modulus $m$.

- **Trường hợp $m = p$ (Số nguyên tố):**
    
    Chu kỳ cực đại của dãy đầu ra bậc $n$ là:
    
    $$T_{max} = p^n - 1$$
    
- **Trường hợp $m$ tổng quát:**
    
    Giả sử $m$ có dạng phân tích thừa số nguyên tố $m = p_1^{e_1}p_2^{e_2}\dots p_s^{e_s}$, chu kỳ cực đại của dãy được xác định bởi công thức:
    
    $$T_{max} = \text{lcm}(p_1^{e_1-1}(p_1^n-1), p_2^{e_2-1}(p_2^n-1), \dots, p_s^{e_s-1}(p_s^n-1))$$

**Điều kiện đạt chu kỳ cực đại:** Một Fibonacci $\mathbb{Z}/(m)$-LFSR đạt được chu kỳ cực đại nếu và chỉ nếu đa thức đặc trưng $f(x)$ của nó là một **đa thức nguyên thủy** (primitive polynomial) trên $\mathbb{Z}/(m)$.
> Định nghĩa của **đa thức nguyên thủy** sẽ được trình bày rõ hơn ở phần 2 Kiến thức nền.

---
## 1.4 Bài toán Truncated Fibonacci $\mathbb{Z}/(m)$-LFSR
Trong mật mã học, tính không thể dự đoán (unpredictability) là một yêu cầu sống còn đối với các bộ tạo dãy. Nếu một kẻ tấn công có thể thu thập đủ dữ liệu để dự đoán các phần tử tiếp theo của dãy khóa, hệ thống mã dòng đó coi như bị phá vỡ hoàn toàn.

Như đã thảo luận, thuật toán Berlekamp-Massey có thể khôi phục toàn bộ dãy nếu biết toàn bộ các bit đầu ra. Do đó, các thiết kế hiện đại chỉ xuất ra một phần thông tin, tạo nên bài toán **LFSR bị cắt cụt (Truncated LFSR)**.

### 1.4.1. Mô hình toán học

Giả sử chúng ta có một Fibonacci $\mathbb{Z}/(m)$-LFSR bậc $n$ với modulo $m$. Gọi $k = \lceil \log_2 m \rceil$ là độ dài bit cần để biểu diễn các phần tử của vành. Mỗi phần tử $a_i$ trong dãy sẽ được phân tách thành hai phần:

- **Phần công khai ($y_i$):** Gồm $h$ bit cao nhất (high-order bits) mà kẻ tấn công quan sát được từ kênh truyền.
    
- **Phần bí mật ($z_i$):** Gồm $\ell$ bit thấp nhất (low-order bits) đã bị lược bỏ.

Ta luôn có:
$$
h+\ell=k.
$$
    

Mối quan hệ giữa giá trị đầy đủ và giá trị cắt cụt được biểu diễn bằng công thức cốt lõi:

$$a_i = 2^\ell y_i + z_i, \quad i = 0, 1, 2, \dots$$

Trong đó $0 \le z_i < 2^\ell$.

<u>**Ví dụ**</u>: Cho một Truncated Fibonacci $\mathbb{Z}/(997)$-LFSR với các thông số sau đây:
- **Modulo $m = 997$**: Khi đó $k = \lceil \log_2 997 \rceil = 10$ bit là số bit của giá trị lớn nhất trong vành.
    
- **Số bit cao công khai $h = 6$**: Đây là số bit mà kẻ tấn công thu thập được.
    
- **Số bit thấp bị cắt $\ell = k - h = 4$**: Đây là phần bit thấp bị cắt mất.
- **Bậc $n = 2$**: Sử dụng 2 thanh ghi.
    
- **Hệ số phản hồi**: $c_1 = 5, c_0 = 7$.
    
- **Trạng thái ban đầu:** $a_0 = 400, a_1 = 300$.

Ta có công thức hồi quy của dãy là: $$a_{i+2} \equiv 5a_{i+1} + 7a_i \pmod{997}$$Với $a_0 = 400, a_1 = 300$, ta có quá trình sinh dãy như sau:

- **Với $i=0$**: $a_2 \equiv 5a_1 + 7a_0 = 5(400) + 7(300) = 4300 \equiv \mathbf{312} \pmod m$
	-  Ta có biểu diễn nhị phân của $312 =010011 1000_2$ nên giá trị $y_2$ sẽ là $6$ bit đầu tức $y_2=010011_2=19$, và $z_2$ sẽ là $4$ bit cuối tức $z_2=1000_2=8$.
- **Với $i=1$**: $a_3 \equiv 5a_2 + 7a_1 = 5(312) + 7(300) = 3600 \equiv \mathbf{669} \pmod m$
	-  Ta có biểu diễn nhị phân của $669 =101001 1101_2$ nên $y_3=101001_2=41$, và  $z_3=1101_2=13$.
- Với $i=2$: $a_4 \equiv 5a_3 + 7a_2 = 5(669) + 7(312)= 5529 \equiv \mathbf{544} \pmod{997}$
	- Ta có biểu diễn nhị phân của $544 = 1000100000_2$ nên $y_4=100010_2=34$, và $z_4=0000_2=0.$
- Với $i=3$: $a_5 \equiv 5a_4 + 7a_3 = 5(544) + 7(669)= 7403 \equiv \mathbf{424} \pmod{997}$
	- Ta có biểu diễn nhị phân của $424 = 0110101000_2$ nên $y_5=011010_2=26$, và $z_5=1000_2=8$.

Từ góc nhìn tấn công, bài toán đặt ra là: chỉ từ các giá trị công khai
$$y_2,y_3,y_4,y_5,\ldots = 19,41,34,26,\ldots$$
kẻ tấn công phải tìm cách khôi phục lại các giá trị đầy đủ
$$a_2,a_3,a_4,a_5\ldots=312,669,544,424,\ldots$$
hay tương đương là tìm được các phần bit thấp bị ẩn
$$z_2,z_3,z_4,z_5\dots=8,13,0,8,\ldots$$
> vì mỗi phần tử đều có dạng $a_i = 2^\ell y_i + z_i.$

Khi đã khôi phục được đủ nhiều phần tử liên tiếp của dãy, kẻ tấn công có thể lần ngược lại để xác định **trạng thái ban đầu** của hệ, tức là khôi phục $(a_0, a_1)=(400,300)$. Đây chính là mục tiêu cốt lõi của bài toán dự đoán đối với Truncated Fibonacci $\mathbb{Z}/(m)$-LFSR.

---
### 1.4.2. Mục tiêu của cuộc tấn công

Chúng ta sẽ tập trung vào việc khôi phục toàn bộ thông tin của hệ thống từ dãy truncated quan sát được $(y_0, y_1, \dots, y_{N-1})$. Có $3$ kịch bản chính sẽ được ta nghiên cứu:


1. **Kịch bản biết trước Modulus ($m$) và các hệ số phản hồi ($c_0, c_1, \dots, c_{n-1}$ ):** Kẻ tấn công biết modulus $m$  và các hệ số phản hồi $c_j$ nhưng chưa biết trạng thái ban đầu $a_j$. Mục tiêu là khôi phục lại trạng thái ban đầu $(a_0, a_1, \dots, a_{n-1})$.
    
2. **Kịch bản biết trước Modulus ($m$):** Kẻ tấn công biết modulus $m$  nhưng chưa biết các hệ số phản hồi $c_j$ và trạng thái ban đầu $a_j$. Mục tiêu là khôi phục các hệ số $(c_0, c_1, \dots, c_{n-1})$ và trạng thái ban đầu $(a_0, a_1, \dots, a_{n-1})$.

3. **Kịch bản không biết Modulus ($m$):** Đây là kịch bản khó nhất khi tất cả tham số gồm modulo $m$, hệ số phản hồi $c_j$ và trạng thái ban đầu đều là ẩn số. Kẻ tấn công phải khôi phục toàn bộ các giá trị này chỉ từ dãy $y_i$

Việc khôi phục thông tin từ các dữ liệu cắt cụt $y_i$ đặt ra một thách thức lớn: làm sao để xử lý sai số do các bit $z_i$ gây ra khi chúng ta không thể giải hệ phương trình tuyến tính một cách trực tiếp? Câu trả lời nằm ở sự kết hợp giữa đại số hiện đại và lý thuyết lưới (Lattice).

> Để chuẩn bị cho lý thuyết tấn công bằng lattice ở phần 3, ta cần tìm hiểu các khái niệm nền tảng ở phần 2: characteristic polynomial, annihilating polynomial, minimal polynomial, primitive polynomial, lattice và resultant.

---
# 2. Kiến thức nền
## 2.1 Các loại đa thức trong dãy hồi quy tuyến tính

### 2.1.1 Đa thức đặc trưng
<u>**Định nghĩa**</u> (Characteristic polynomial): Cho dãy hồi quy tuyến tính $\underline{a} = (a_i)_{i \ge 0}$ trên vành $\mathbb{Z}/(m)$ thỏa mãn hệ thức hồi quy bậc $n$ có dạng:

$$a_{i+n} \equiv c_{n-1}a_{i+n-1} + c_{n-2}a_{i+n-2} + \dots + c_0a_i \pmod m, \quad i = 0, 1, 2, \dots$$

Khi đó, **đa thức đặc trưng** của dãy $\underline{a}$ được định nghĩa là đa thức $f(x) \in (\mathbb{Z}/(m))[x]$ có dạng monic:

$$f(x) = x^n - c_{n-1}x^{n-1} - c_{n-2}x^{n-2} - \dots - c_0$$
Trong đó $c_0,c_1,\dots,c_{n-1} \in \mathbb{Z}/(m)$ không đồng thời bằng không và $n\geq1$

<u>**Ví dụ**</u>: Xét một LFSR bậc $n=4$ hoạt động trên vành $\mathbb{Z}/(13)$ với các hệ số phản hồi: $c_3=1, c_2=0, c_1=5, c_0=2$.

Hệ thức hồi quy của dãy sẽ là:

$$a_{i+4} \equiv a_{i+3} + 5a_{i+1} + 2a_i \pmod{13}$$

Đa thức đặc trưng tương ứng là:

$$f(x) = x^4 - x^3 - 5x - 2$$

---
### 2.1.2 Đa thức tối tiểu và đa thức triệt tiêu

<u>**Định nghĩa**</u> (Minimal Polynomial): Trong tất cả các đa thức đặc trưng sinh ra dãy $\underline a=(a_i)_{i\ge 0}$, đa thức có bậc nhỏ nhất được gọi là **đa thức tối tiểu** của dãy.

<u>**Định nghĩa**</u> (Annihilating Polynomial): Đa thức
$$
g(x)=d_sx^s+d_{s-1}x^{s-1}+\cdots+d_1x+d_0
$$
được gọi là **đa thức triệt tiêu** của dãy $\underline a$ nếu với mọi $i\ge 0$ ta có
$$
d_sa_{i+s}+d_{s-1}a_{i+s-1}+\cdots+d_1a_{i+1}+d_0a_i\equiv 0 \pmod m
$$
Hay viết gọn hơn:
$$
\sum_{j=0}^{s} d_j a_{i+j}\equiv 0 \pmod m,\qquad \forall i\ge 0
$$

> Điểm cần nhấn mạnh là một đa thức triệt tiêu không chỉ đúng tại một vị trí cố định của dãy, mà đúng với **mọi cửa sổ trượt liên tiếp** của dãy. Nói cách khác, cùng một bộ hệ số $(d_0,d_1,\dots,d_s)$ phải triệt tiêu được mọi đoạn
> $$(a_i,a_{i+1},\dots,a_{i+s})$$
khi $i$ thay đổi. Vì vậy, annihilating polynomial mô tả một quan hệ truy hồi tuyến tính đúng với **toàn bộ cấu trúc của dãy**, chứ không rời rạc tại một vài chỉ số.

<u>**Ví dụ**</u>: Xét dãy trên $\mathbb Z/(11)$ thỏa recurrence
$$
a_{i+2}\equiv a_{i+1}+a_i \pmod{11}.
$$
Đặt trạng thái đầu là $a_0=1$, $a_1=2$, ta thu được
$$
a_2=3,\quad a_3=5,\quad a_4=8,\quad a_5=2,\dots
$$
Do đó, đa thức đặc trưng của dãy là
$$
f(x)=x^2-x-1.
$$
Từ đa thức đặc trưng, ta suy ra được mối quan hệ như sau:
$$
a_{i+2}-a_{i+1}-a_i\equiv 0 \pmod{11}
$$
Chẳng hạn:
$$
a_2-a_1-a_0=3-2-1=0,
$$
$$
a_3-a_2-a_1=5-3-2=0,
$$
$$
a_4-a_3-a_2=8-5-3=0.
$$
Vì thế $f(x)$ là một annihilating polynomial của dãy.

Tuy nhiên, $f(x)$ không phải annihilating polynomial duy nhất. Nếu ta lấy một đa thức bất kỳ $G(x)$ rồi nhân với $f(x)$, thì đa thức thu được vẫn triệt tiêu dãy. Ví dụ, chọn
$$
G(x)=x-1,
$$
ta được
$$
F(x)=G(x)f(x)=(x-1)(x^2-x-1)=x^3-2x^2+1.
$$
Khi đó dãy cũng thỏa mãn recurrence
$$
a_{i+3}-2a_{i+2}+a_i\equiv 0 \pmod{11}.
$$
Kiểm tra trực tiếp:
$$
\begin{aligned}
&a_3-2a_2+a_0 = 5-2\cdot 3+1=0 \\
&a_4-2a_3+a_1 = 8-2\cdot 5+2=0 \\
&a_5-2a_4+a_2 = 2-2\cdot 8+3=-11\equiv 0 \pmod{11}
\end{aligned}
$$
Do đó, $F(x)=x^3-2x^2+1$ cũng là một annihilating polynomial của cùng dãy, mặc dù nó có bậc lớn hơn $f(x)$.

<u>**Giải thích**</u>: Nếu xem $T$ là toán tử dịch chỉ số, tức là
$$
(Ta)_i=a_{i+1}
$$
Thì recurrence do đa thức đặc trưng $f(x)$ sinh ra có thể viết ngắn gọn dưới dạng
$$
f(T)\ \underline a = 0.
$$
Bây giờ, với một đa thức bất kỳ $G(x)$, ta có
$$
(Gf)(T)\ \underline a = G(T)\bigl(f(T)\ \underline a\bigr)=G(T)\cdot 0=0.
$$
Điều này cho thấy mọi đa thức có dạng
$$
F(x)=f(x)\ G(x)
$$
đều là annihilating polynomial của dãy.


> Trong thiết lập lý tưởng, đặc biệt khi đa thức tối tiểu sinh ra toàn dãy, mọi annihilating polynomial đều chứa đa thức tối tiểu như một **nhân tử chung**. Khi đó, nếu $f(x)$ là đa thức tối tiểu, thì với mọi annihilating polynomial $F(x)$ ta có thể viết:
>$$F(x)=f(x).G(x)$$
với một đa thức nào đó $G(x)$. Đây là ý tưởng nền tảng cho các bước tấn công ở các phần sau: ta có thể tìm nhiều annihilating polynomials bậc cao hơn từ dữ liệu truncated, rồi lấy ước chung lớn nhất (GCD) của chúng để khôi phục lại đa thức đặc trưng thật của bộ sinh.

---
### 2.1.3 Chu kỳ và đa thức nguyên thủy

<u>**Định nghĩa**</u> (Period): Giả sử $f(x)$ là một đa thức monic bậc $n$ trên vành $\mathbb{Z}/(m)$. Nếu $\gcd(f(0), m) = 1$, tồn tại một số nguyên dương $T$ sao cho $x^T - 1$ chia hết cho $f(x)$ trong vành đa thức $\mathbb{Z}/(m)[x]$. Giá trị $T$ nhỏ nhất thỏa mãn điều kiện này được gọi là **chu kỳ của $f(x)$ trên $\mathbb{Z}/(m)$**, ký hiệu là $per(f(x), m)$.

<u>**Định nghĩa**</u> (Primitive Polynomial): Một đa thức monic $f(x)$ bậc $n$ được gọi là **đa thức nguyên thủy** trên vành $\mathbb{Z}/(m)$ nếu nó thỏa mãn các điều kiện về chu kỳ cực đại tùy theo cấu trúc của $m$:

1. **Trường hợp $m = p$ ($p$ là số nguyên tố):** $f(x)$ là nguyên thủy nếu chu kỳ của nó đạt giá trị cực đại:
    
    $$per(f(x), p) = p^n - 1$$
    
2. **Trường hợp $m = p^e$ ($e \ge 2$):** $f(x)$ là nguyên thủy nếu:
    
    $$per(f(x), p^e) = p^{e-1}(p^n - 1)$$
    
1. **Trường hợp $m$ là hợp số ($m = \prod p_i^{e_i}$):** $f(x)$ được gọi là nguyên thủy trên $\mathbb{Z}/(m)$ nếu với mọi $i$, đa thức $f(x)\bmod p_i^{e_i}$ là primitive polynomial trên $\mathbb Z/(p_i^{e_i})$.

<u>**Ví dụ**</u>: Cho vành $\mathbb{Z}/(2)$. Đa thức $f(x) = x^2 + x + 1$ là đa thức nguyên thủy vì:
- Bậc $n=2$, $p=2$.
- Chu kỳ cực đại: $T =2^2 - 1 = 3$.
- Kiểm tra: $x^T-1 = (x-1)(x^2+x+1)$ chia hết cho $f(x)$.
$\Rightarrow$ Vậy $per(f(x), 2) = 3$, suy ra $f(x)$ là nguyên thủy.



> Nhưng ta phải chú ý rằng chu kỳ của $f(x)$ phải là giá trị $T$ nhỏ nhất thỏa mãn $f(x)|x^T-1$. Nghĩa là nếu $T$ có nhiều ước nhỏ ($T=t_0.t_1...$) thì ta cần kiểm tra liệu $f(x)$ có phải ước của $x^{t_0}-1$ hay $x^{t_1}-1\ldots$ không.

---
## 2.2 Lattice và các thuật toán giảm cơ sở lattice

Trong phần này, ta giới thiệu các khái niệm cơ bản về **lattice** và các thuật toán **lattice reduction**, vì đây là công cụ trung tâm được sử dụng ở các phần sau để khôi phục các quan hệ tuyến tính ẩn từ truncated outputs. 

Ý tưởng chung là: thay vì giải trực tiếp các hệ thức đồng dư phức tạp, ta xây dựng một lattice sao cho các quan hệ đại số cần tìm tương ứng với những vector ngắn trong lattice đó. Khi đó, bài toán khôi phục thông tin bí mật có thể được chuyển thành bài toán tìm vector ngắn hoặc gần ngắn trong lattice.

### 2.2.1 Định nghĩa lattice

![](images/2.png)

<u>**Định nghĩa**</u> (**Lattice**):   là một nhóm cộng rời rạc của không gian Euclid $\mathbb{R}^n$. Cụ thể, cho $s$ vector độc lập tuyến tính
$$
b_1, b_2, \dots, b_s \in \mathbb{R}^n,
$$
ta định nghĩa lattice sinh bởi các vector này là
$$
L = \left\{ v \mid v = c_1 b_1 + c_2 b_2 + \dots + c_s b_s \mid c_1, c_2, \dots, c_s \in \mathbb{Z} \right\}
$$
Nói cách khác, lattice là tập hợp tất cả các tổ hợp tuyến tính **nguyên** của một hệ vector độc lập tuyến tính. Tập các vector
$$
{b_1, b_2, \dots, b_s}
$$
được gọi là một **cơ sở** (*basis*) của lattice $L$, còn số nguyên $s$ được gọi là **hạng** (*rank*) của lattice. Nếu $s = n$, tức số vector cơ sở bằng đúng số chiều của không gian, thì $L$ được gọi là một **full-rank lattice**.

<u>**Định nghĩa**</u> (**Định thức của Lattice**): Ký hiệu $B$ là ma trận $s \times n$ có các hàng là các vector cơ sở $b_1, b_2, \dots, b_s$, thì **định thức** của lattice $L$ được định nghĩa bởi
$$
\det(L) = \sqrt{\det(BB^T)},
$$
trong đó $B^T$ là ma trận chuyển vị của $B$. Đại lượng này phản ánh mật độ phân bố của các điểm lattice trong không gian: định thức càng nhỏ thì các điểm lattice càng dày, còn định thức càng lớn thì các điểm lattice càng thưa.

---
### 2.2.2 Successive minima và vector ngắn nhất

<u>**Định nghĩa**</u> (**Successive Minima**): Để mô tả cấu trúc hình học của một lattice, người ta xét các **successive minima**. Với mỗi $i$, ta ký hiệu
$$
\lambda_i(L)
$$
là bán kính nhỏ nhất của quả cầu tâm gốc tọa độ chứa ít nhất $i$ vector độc lập tuyến tính của lattice $L$.


![](images/3.png)

> Trong Lattice rank $n$ thì sẽ có tất cả $n$ **Successive Minima**.

Trường hợp đặc biệt quan trọng nhất là $\lambda_1(L)$ vì đây chính là độ dài của **vector khác không ngắn nhất** trong lattice. Nói cách khác, nếu $v \in L$ và $v \neq 0$, thì vector ngắn nhất của lattice là vector thỏa mãn
$$
|v| = \lambda_1(L).
$$
> Ở đây, với một vector $v$, ta dùng chuẩn Euclid $|v|$ để đo độ dài của vector đó.

Trong toàn bộ lý thuyết lattice reduction, việc tìm hoặc xấp xỉ $\lambda_1(L)$ là một nhiệm vụ trung tâm. Trong bối cảnh của bài toán truncated LFSR, những vector ngắn này thường biểu diễn các quan hệ tuyến tính hoặc các annihilating polynomials có hệ số nhỏ, nên việc tìm được chúng là bước then chốt của quá trình tấn công.

---
### 2.2.3 Gaussian heuristic

<u>**Định nghĩa**</u>: **Gaussian heuristic** là một công cụ quan trọng để ước lượng độ dài của vector ngắn nhất trong Lattice. Giả sử $L$ là một full-rank lattice trong $\mathbb{R}^n$, và $C$ là một tập đo được trong $\mathbb{R}^n$ có thể tích $\mathrm{vol}(C)$. Gaussian heuristic phát biểu rằng số điểm lattice nằm trong $C$ có thể được ước lượng xấp xỉ bởi
$$
\frac{\mathrm{vol}(C)}{\det(L)}.
$$
> Trực giác của công thức này là: nếu các điểm lattice phân bố gần giống như ngẫu nhiên đều trong không gian, thì số điểm rơi vào một miền nào đó sẽ tỷ lệ với thể tích của miền đó, sau khi chuẩn hóa bởi mật độ điểm lattice.

<u>**Bổ đề 1**</u>: Độ dài của vector ngắn nhất có thể được ước lượng bởi công thức:
$$
\lambda_1(L) \approx \sqrt{\frac{n}{2\pi e}} \cdot (\det L)^{1/n}.
$$
> Công thức này rất quan trọng trong bài toán của báo cáo, nhưng cần hiểu đúng vai trò của nó. Gaussian heuristic không dự đoán trực tiếp độ dài của vector mục tiêu mà ta muốn tìm. Nó ước lượng scale tự nhiên của các vector ngắn trong lattice. Vì vậy, nếu vector mục tiêu có norm nhỏ hơn đáng kể so với ngưỡng Gaussian heuristic, vector đó sẽ nổi bật hơn so với nền lattice và LLL/BKZ có nhiều cơ hội tìm thấy hơn. Ngược lại, nếu vector mục tiêu chỉ xấp xỉ hoặc lớn hơn ngưỡng này, nó dễ bị lẫn với các vector ngắn khác.

---
### 2.2.4 Hai bài toán SVP và CVP

Trong lý thuyết lattice, có hai bài toán xuất hiện rất nhiều trong mật mã học là bài toán tìm vector ngắn nhất trong lưới (**Shortest Vector Problem**) và bài toán tìm một vector gần với một điểm cho trước nhất trong lưới (**Closest Vector Problem**).

<u>**Định nghĩa**</u> (**Shortest Vector Problem (SVP)**): Cho trước một cơ sở của lattice $L$, mục tiêu là tìm một vector $v \in L$ sao cho

$$
|v| = \lambda_1(L).
$$

Nói cách khác, SVP yêu cầu tìm đúng vector khác không ngắn nhất trong lattice.

![](images/4.png)

<u>**Định nghĩa**</u> (**Closest Vector Problem (CVP)**: Cho trước một cơ sở của lattice $L$ và một điểm đích $t \in \mathbb{R}^n$, mục tiêu là tìm một vector $v \in L$ sao cho

$$
|v - t| \le |u - t|, \qquad \forall u \in L.
$$

Tức là ta cần tìm điểm lattice gần điểm $t$ nhất. Nếu SVP quan tâm đến vector ngắn nhất tính từ gốc tọa độ, thì CVP quan tâm đến vector lattice gần nhất với một điểm cho trước.

![](images/5.png)

> Hai bài toán này đều có vai trò rất lớn trong mật mã học. Trong nhiều kỹ thuật tấn công bằng lattice, bài toán ban đầu thường được đưa về một dạng của SVP hoặc CVP rồi sau đó sử dụng các thuật toán giảm cơ sở lattice để giải chúng.

---
### 2.2.5 Các thuật toán giảm cơ sở lattice

Trong thực tế, một lattice thường được cho bởi một cơ sở ban đầu không đẹp: các vector cơ sở có thể rất dài, rất lệch nhau, và không phản ánh rõ hình học thật sự của lattice. Vì vậy, trước khi tìm vector ngắn, ta thường áp dụng các thuật toán **lattice reduction** để biến đổi cơ sở ban đầu thành một cơ sở mới ngắn hơn và gần trực giao hơn.

![](images/6.png)

Các thuật toán giải SVP thường được chia thành hai nhóm chính:

* **Thuật toán xấp xỉ** (*approximation algorithms*), chẳng hạn như **LLL** và **BKZ**.
* **Thuật toán chính xác** (*exact algorithms*), chẳng hạn như **Kannan’s enumeration** và **AKS sieve**.

> Mục tiêu của lattice reduction không nhất thiết là tìm ngay vector ngắn nhất, mà là tạo ra một cơ sở tốt hơn để hỗ trợ việc giải các bài toán như SVP và CVP. 
#### Thuật toán LLL

Thuật toán **LLL** do Lenstra, Lenstra và Lovász đề xuất là thuật toán lattice reduction nổi tiếng nhất. Thuật toán này chạy trong thời gian đa thức và trả về một cơ sở đã được reduction, trong đó các vector đầu thường khá ngắn so với cơ sở ban đầu.

LLL không đảm bảo tìm được vector ngắn nhất chính xác, nhưng nó cho một nghiệm xấp xỉ đủ tốt trong nhiều bài toán thực tế. Nhờ tính hiệu quả và chi phí tính toán thấp, LLL thường được dùng như bước reduction cơ bản đầu tiên.

#### Thuật toán BKZ

Thuật toán **BKZ** do Schnorr và Euchner đề xuất là một mở rộng theo khối của LLL. Thay vì reduction cục bộ trên từng cặp vector, BKZ thực hiện reduction mạnh hơn trên các khối con có kích thước lớn hơn. Nhờ đó, BKZ thường tạo ra cơ sở tốt hơn LLL và cho các vector ngắn hơn.

Tuy nhiên, chất lượng reduction tốt hơn này đi kèm với chi phí tính toán lớn hơn. Khi kích thước khối tăng, độ phức tạp của BKZ có thể tăng rất nhanh, thậm chí tới mức siêu đa thức trong thực tế. Vì vậy, BKZ mạnh hơn nhưng cũng chậm hơn LLL.

---
### 2.2.6 Vai trò của lattice reduction trong báo cáo

Trong bài toán dự đoán truncated Fibonacci $\mathbb{Z}/(m)$-LFSR, lattice reduction được sử dụng như một công cụ để chuyển các đầu ra bị cắt cụt thành các quan hệ đại số có thể khai thác được. Cụ thể, từ các high-order bits quan sát được, ta xây dựng một lattice sao cho những vector ngắn trong lattice đó tương ứng với các annihilating polynomials hoặc các quan hệ tuyến tính giữa các phần tử của dãy.

Sau khi áp dụng các thuật toán reduction như LLL hoặc BKZ, cơ sở rút gọn của lattice có thể chứa các vector đủ ngắn để suy ra những quan hệ cần thiết. Từ đó, ta có thể tiếp tục khôi phục các tham số modulus ($m$), các hệ số phản hồi ($c$) và cả trạng thái ban đầu của LFSR.

---
## 2.3 Kannan’s Embedding Method
Kannan’s Embedding Method là một kỹ thuật quan trọng dùng để chuyển một bài toán **Closest Vector Problem (CVP)** thành một bài toán **Shortest Vector Problem (SVP)**. Ý tưởng cốt lõi của phương pháp này là: nếu một vector đích $t$ nằm gần một điểm lattice nào đó, thì hiệu giữa chúng sẽ là một vector sai số **ngắn**. Thay vì tìm trực tiếp điểm lattice gần $t$ nhất, ta nhúng $t$ vào một lattice mới sao cho vector sai số này xuất hiện như một vector ngắn trong lattice nhúng.

Cụ thể, giả sử $B={b_1,b_2,\dots,b_n}$ là một cơ sở của một lattice trong $\mathbb{R}^n$, và $t=(t_1,t_2,\dots,t_n)$ là một vector đích. Nếu nghiệm của bài toán CVP là một điểm lattice có dạng

$$  
v=c_1b_1+c_2b_2+\cdots+c_nb_n,  
$$

thì do $v$ gần $t$, ta có thể viết

$$  
t \approx \sum_{i=1}^n c_i b_i.  
$$

Nói chính xác hơn, tồn tại một vector sai số nhỏ $e$ sao cho

$$  
t=\sum_{i=1}^n c_i b_i + e.  
$$

Ở đây, $e$ chính là khoảng cách giữa vector đích $t$ và điểm lattice gần nhất của nó. Vì $e$ nhỏ, nên nếu ta có thể xây dựng một lattice mới chứa vector $(e,q)$ với $q$ là một hằng số phù hợp, thì việc tìm điểm gần nhất trong bài toán CVP ban đầu sẽ được quy về việc tìm một vector ngắn trong lattice mới đó.

Theo quy ước lấy các vector cơ sở làm **hàng** của ma trận, ta xét lattice $(n+1)$ chiều có cơ sở

$$  
B'=  
\begin{bmatrix}  
B & 0\\
t & q  
\end{bmatrix}
$$

Trong đó $q$ là một tham số nhúng (_embedding parameter_). Khi đó, nếu lấy tổ hợp tuyến tính với hệ số $(-c_1,-c_2,\dots,-c_n,1)$, ta thu được vector:

$$  
(-c_1,-c_2,\dots,-c_n,1) \times B'=(e,q)
$$

Thật vậy, từ

$$  
t=\sum_{i=1}^n c_i b_i + e  
$$

suy ra:
$$  
t-\sum_{i=1}^n c_i b_i=e.  
$$

> Do đó, vector $(e,q)$ thuộc lattice mới. Nếu $e$ đủ nhỏ và $q$ được chọn hợp lý, thì $(e,q)$ sẽ là một vector ngắn trong lattice nhúng. Khi đó, bài toán CVP ban đầu được chuyển thành bài toán tìm vector ngắn trong lattice $B'$.

Ý nghĩa của tham số $q$ là làm cho vector đích $(e,q)$ trở nên cân bằng giữa các tọa độ. Nếu $q$ quá nhỏ, vector lời giải có thể không đủ nổi bật so với các vector ngắn khác trong lattice. Ngược lại, nếu $q$ quá lớn, chỉ riêng tọa độ cuối cũng đủ làm vector lời giải trở nên quá dài. Vì vậy, trong thực hành, $q$ thường được chọn cùng cỡ với độ lớn dự kiến của sai số $e$.


Trong báo cáo này, Kannan’s Embedding Method sẽ được dùng trong bước khôi phục trạng thái ban đầu của truncated Fibonacci $\mathbb{Z}/(m)$-LFSR. Sau khi biểu diễn mỗi phần tử dưới dạng $a_i=2^\ell y_i+z_i$, các low-order bits $z_i$ trở thành những ẩn nhỏ cần xác định. Bằng cách dịch tâm các biến này và xây dựng một lattice nhúng thích hợp, ta có thể biến bài toán khôi phục các $z_i$ thành một bài toán tìm vector ngắn. Đây chính là cầu nối giữa mô hình đại số của truncated sequence và các kỹ thuật lattice attack sẽ được trình bày ở các phần sau.

---
## 2.4 Resultant
Resultant là một công cụ quan trọng trong đại số, thường được dùng để kiểm tra xem hai đa thức có nhân tử chung hay không. Trong báo cáo này, resultant đóng vai trò đặc biệt quan trọng vì nó được dùng để hỗ trợ bước khôi phục modulus trong bài toán truncated Fibonacci $\mathbb Z/(m)$-LFSR. 

<u>**Định nghĩa**</u>: Cho hai đa thức $g(x)$ bậc $u$ và $h(x)$ bậc $v$ trong vành đa thức $R[x]$:
$$
g(x)=a_u x^u+a_{u-1}x^{u-1}+\cdots+a_0
$$
$$
h(x)=b_v x^v+b_{v-1}x^{v-1}+\cdots+b_0
$$
Trong đó $u,v\in\mathbb N$. **Resultant** của $g(x)$ và $h(x)$, ký hiệu là $R(g,h)$, được định nghĩa là định thức của ma trận Sylvester kích thước $(u+v)\times(u+v)$:
$$
R(g,h)=
\det
\begin{pmatrix}
\left| \begin{array}{cccccccc}
a_u & a_{u-1} & \cdots & a_0 & 0 & & \cdots & 0 \\
0 & a_u & a_{u-1} & \cdots & a_0 & 0 & \cdots & 0 \\
\vdots & & & & & & & \vdots \\
0 & \cdots & 0 & a_u & a_{u-1} & & \cdots & a_0 \\
b_v & b_{v-1} & \cdots & & b_0 & 0 & \cdots & 0 \\
0 & b_v & b_{v-1} & \cdots & & b_0 & \cdots & 0 \\
\vdots & & & & & & & \vdots \\
0 & \cdots & 0 & b_v & b_{v-1} & & \cdots & b_0
\end{array} \right|
\begin{array}{l}
\left. \vphantom{\begin{array}{c} a_u \\ 0 \\ \vdots \\ 0 \end{array}} \right\} v \\
\left. \vphantom{\begin{array}{c} b_v \\ 0 \\ \vdots \\ 0 \end{array}} \right\} u
\end{array}
\end{pmatrix}
$$

<u>**Ví dụ**</u>: Xét hai đa thức trên $\mathbb Z$:
$$
f(x)=x^3+2x^2-5x-6,
$$
$$
g(x)=x^2+x-6.
$$
Khi đó ma trận Sylvester là
$$
S=
\begin{vmatrix}
1 & 2 & -5 & -6 & 0 \\
0 & 1 & 2 & -5 & -6 \\
1 & 1 & -6 & 0 & 0 \\
0 & 1 & 1 & -6 & 0 \\
0 & 0 & 1 & 1 & -6
\end{vmatrix}
$$
Ta tính được định thức:
$$
\det(S)=0.
$$
Do đó, $f(x)$ và $g(x)$ có nhân tử chung.

<u>**Định lý 1**</u>: Cho $m=p_1^{e_1}p_2^{e_2}\cdots p_s^{e_s}$, với $m>1$. Gọi $\underline a$ là một dãy hồi quy tuyến tính trên $\mathbb Z/(m)$, và $f(x)$ là đa thức tối tiểu của $\underline a$ trên $\mathbb Z/(m)$ có bậc $n$. Nếu với mọi $i\in{1,2,\dots,s}$, đa thức $f(x)\bmod p_i$ là đa thức tối tiểu của dãy $\underline a \bmod p_i$ trên $\mathbb F_{p_i}$, thì
$$
m^n \mid R\big(F^{(1)}(x),F^{(2)}(x)\big)
$$
với mọi cặp đa thức triệt tiêu $F^{(1)}(x),F^{(2)}(x)$ của dãy $\underline a$. 

>Kết quả này là cơ sở để sử dụng resultant trong bước khôi phục modulus ở các phần sau. 

---
## 2.5 Giả thiết và phạm vi

Trước khi đi vào các lattice attacks, ta cố định một số giả thiết chung để tránh nhầm lẫn giữa mô hình toán học lý tưởng và quá trình triển khai thực tế. Các giả thiết này cũng giúp xác định rõ từng case tấn công trong Section 3 đang được áp dụng trong bối cảnh nào.

| Ký hiệu / giả thiết | Ý nghĩa |
|---|---|
| $n$ | Bậc của Fibonacci $\mathbb Z/(m)$-LFSR. Trong báo cáo này, ta giả sử $n$ đã biết. |
| $m$ | Modulus của vành $\mathbb Z/(m)$. Tùy từng case, $m$ có thể đã biết hoặc cần khôi phục. |
| $k=\lceil\log_2 m\rceil$ | Số bit cần để biểu diễn các phần tử của $\mathbb Z/(m)$. |
| $h$ | Số bit cao công khai trong mỗi output. |
| $\ell$ | Số bit thấp bị ẩn, với $h+\ell=k$. |
| $a_i=2^\ell y_i+z_i$ | Mô hình truncated output, trong đó $y_i$ đã biết và $0\le z_i<2^\ell$. |
| $N$ | Số lượng truncated outputs liên tiếp mà attacker quan sát được. |

Ta giả sử các giá trị $y_0,y_1,\dots,y_{N-1}$ là các high-order bits liên tiếp của cùng một dãy Fibonacci $\mathbb Z/(m)$-LFSR. Ngoài ra, dãy được giả sử không suy biến: trạng thái ban đầu không đồng dư với vector không modulo mọi ước nguyên tố của $m$, và đa thức tối tiểu của dãy có bậc đúng bằng $n$.

Các bước sử dụng lattice reduction trong báo cáo mang tính heuristic ở một số điểm. Cụ thể, ta dùng Gaussian heuristic để ước lượng scale tự nhiên của các vector ngắn trong lattice, rồi thiết kế lattice sao cho vector mục tiêu nhỏ hơn scale này đủ nhiều để LLL/BKZ có cơ hội tìm thấy khi số lượng truncated digits đủ lớn.

| Case | Thông tin attacker biết | Thông tin cần khôi phục | Giả thiết riêng |
|---|---|---|---|
| Case I | $m$, $n$, coefficients $(c_0,\dots,c_{n-1})$, truncated outputs $y_i$ | Initial state $(a_0,\dots,a_{n-1})$ | Kannan embedding tìm được vector chứa các low bits đã dịch tâm. |
| Case II | $m$, $n$, truncated outputs $y_i$ | Coefficients $(c_0,\dots,c_{n-1})$ và initial state | Có thể tìm đủ annihilating polynomials modulo $m$ từ lattice $L_{m,y}$. |
| Case III | $n$, $h$, $\ell$, truncated outputs $y_i$ | $m$, coefficients và initial state | Modulus gần lũy thừa của $2$: $m=2^{h+\ell}-\Delta_m$ với $0\le\Delta_m<2^\ell$. Cần đủ resultant khác $0$ để khôi phục $m$. |

Trong Case II và Case III, khi thu được các annihilating polynomials, việc lấy $\gcd$ để khôi phục characteristic polynomial được hiểu theo nghĩa lý tưởng. Nếu $m$ là số nguyên tố, ta có thể làm trực tiếp trên $\mathbb F_m[x]$. Nếu $m$ là hợp số, cần xử lý modulo từng ước nguyên tố, lift theo các lũy thừa nguyên tố, rồi ghép lại bằng Chinese Remainder Theorem.

---
# 3. Lattice's Attack

Ở các phần trước, ta đã giới thiệu các khái niệm nền tảng của truncated Fibonacci $\mathbb{Z}/(m)$-LFSR, bao gồm mô hình truy hồi tuyến tính trên vành, các đa thức liên quan, cũng như các công cụ đại số và hình học cần thiết như và resultant và lattice reduction. 

Từ góc nhìn tấn công, điểm cốt lõi của bài toán nằm ở chỗ mặc dù ta không quan sát được toàn bộ dãy $\underline{a}=(a_i)_{i\ge 0}$, nhưng các high-order truncated digits vẫn cho ta một lượng thông tin đại số đủ lớn để suy ra các quan hệ tuyến tính của dãy, từ đó lần lượt khôi phục các tham số của hệ. Ý tưởng biến thông tin bị cắt cụt thành các vector **ngắn** trên lattice sẽ là trục chính của toàn bộ các phương pháp tấn công được trình bày trong phần này.

Trong báo cáo này, ta tổ chức các tấn công theo **ba** kịch bản tăng dần về độ khó:
- <u>**Trường hợp 1**</u>: Giả sử modulus ($m$) và các hệ số phản hồi ($c$) đã biết; khi đó bài toán thu về việc khôi phục trạng thái ban đầu từ các high-order bits đã biết. 
- <u>**Trường hợp 2**</u>: Giả sử chỉ biết modulus $m$; khi đó mục tiêu của ta là tìm các đa thức triệt tiêu (annihilating polynomials) để khôi phục đa thức đặc trưng (characteristic polynomial) rồi mới đến bước khôi phục trạng thái ban đầu.
- <u>**Trường hợp 3**</u>: Trường hợp tổng quát nhất, khi cả modulus lẫn các hệ số phản hồi đều chưa biết; lúc này pipeline tấn công phải bao gồm cả bước khôi phục modulus bằng resultant, khôi phục đa thức đặc trưng bằng đa thức triệt tiêu, và cuối cùng là khôi phục trạng thái ban đầu.

---
## 3.1 Mô hình tấn công và ký hiệu

Xét một Fibonacci $\mathbb{Z}/(m)$-LFSR bậc $n$ sinh ra dãy $\underline{a}=(a_i)_{i\ge 0}$ theo hệ thức truy hồi

$$
a_{i+n} \equiv c_{n-1}a_{i+n-1} + c_{n-2}a_{i+n-2} + \cdots + c_0a_i \pmod m, \qquad i=0,1,2,\dots
$$

trong đó $m>1$ là modulus, còn $(c_0,c_1,\dots,c_{n-1})\in\mathbb{Z}/(m)$ là các hệ số phản hồi. Toàn bộ hệ được xác định bởi ba thành phần: modulus $m$, vector hệ số phản hồi $(c_0,c_1,\dots,c_{n-1})$, và trạng thái ban đầu $(a_0,a_1,\dots,a_{n-1})$. Mục tiêu chung của kẻ tấn công là khôi phục một phần hoặc toàn bộ các đại lượng này chỉ từ các high-order bits của dãy đầu ra.

Đặt $k = \lceil \log_2 m \rceil$ là số bit cần thiết để biểu diễn các phần tử của $\mathbb{Z}/(m)$. Ta giả sử rằng từ mỗi phần tử $a_i$, kẻ tấn công chỉ quan sát được $h$ bit cao, còn $\ell$ bit thấp bị ẩn, với $0 < h < k$ và $h+\ell=k.$ Khi đó mỗi phần tử của dãy có thể được viết dưới dạng

$$
a_i = 2^\ell y_i + z_i, \qquad i=0,1,2,\dots
$$

trong đó $y_i$ là high-order bits đã biết của $a_i$ và $z_i$ là phần low-order bits chưa biết, thỏa

$$
0 \le z_i < 2^\ell.
$$

> Vì vậy, về bản chất, mọi tấn công vào truncated Fibonacci $\mathbb{Z}/(m)$-LFSR đều có thể được nhìn như một bài toán khôi phục các biến ẩn nhỏ $z_i$ từ các giá trị công khai $y_i$.

Để thuận tiện cho việc phân tích, ta ký hiệu đoạn truncated sequence độ dài $N$ là:
$$
\underline{y}^{(N)} = (y_0,y_1,\dots,y_{N-1}),
$$
Và tương tự, đoạn dãy đầy đủ tương ứng với:
$$
\underline{a}^{(N)} = (a_0,a_1,\dots,a_{N-1}).
$$
Trong các phương pháp lattice attack, từ một số lượng đủ lớn các truncated digits đầu tiên

$$
(y_0,y_1,\dots,y_{N-1})
$$

Một công cụ quan trọng trong việc biểu diễn các phần tử về sau theo trạng thái đầu là **ma trận companion**. Cụ thể, nếu ta đặt:

$$
Q=
\begin{pmatrix}
0 & 0 & \cdots & 0 & 0 & c_0 \\
1 & 0 & \cdots & 0 & 0 & c_1 \\
0 & 1 & \cdots & 0 & 0 & c_2 \\
\vdots & \vdots & \ddots & \vdots & \vdots & \vdots \\
0 & 0 & \cdots & 1 & 0 & c_{n-2} \\
0 & 0 & \cdots & 0 & 1 & c_{n-1}
\end{pmatrix}
$$

Thì ta có thể biểu diễn trạng thái tiếp theo của LFSR qua công thức như sau:
$$V_{i+1} \equiv V_{i}.Q \pmod m$$
> <u>**Ví dụ**</u>: Xét tại thời điểm $i=0$, ta có trạng thái $V_0 = (a_0, a_1, \dots, a_{n-1})$, khi ta nhân $V_0$ với ma trận $Q$, ta sẽ được trạng thái mới của LFSR là:$$V_1 = V_0 \cdot Q = (a_1, a_2, \dots, a_n)$$
Ma trận $Q$ đã làm hai việc cùng lúc:
>
>- **Dịch trái:** Đẩy các phần tử $(a_1, \dots, a_{n-1})$ qua một vị trí.
  >  
>- **Tính toán phần tử mới:** Tạo ra $a_n$ dựa trên công thức truy hồi $a_n = \sum c_i a_i$.

Bằng cách **lũy thừa** ma trận, ta có thể xác định trạng thái tại thời điểm $j$ bất kỳ từ trạng thái ban đầu mà không cần tính toán các bước trung gian:

$$(a_j, a_{j+1}, \dots, a_{j+n-1}) \equiv (a_0, a_1, \dots, a_{n-1}) \cdot Q^j \pmod m$$

Nếu ký hiệu cột đầu tiên của ma trận $Q^j$ là vector $(q_{j,0}, q_{j,1}, \dots, q_{j,n-1})^T$, ta có thể biểu diễn trực tiếp phần tử $a_j$ dưới dạng:

$$a_j \equiv \sum_{i=0}^{n-1} q_{j,i} a_i \pmod m$$
> <u>**Note**</u>: $q_{j,i}$ không phải để chỉ phần tử hàng $j$ cột $i$ mà để chỉ **phần tử ở hàng $i$, cột $0$ của ma trận $Q$ lũy thừa $j$**.

Biểu diễn này đặc biệt quan trọng vì nó cho phép chuyển thông tin truncated ở các thời điểm về sau thành một hệ phương trình theo các biến của trạng thái ban đầu. Đây là bước khởi đầu cho cả ba trường hợp tấn công sẽ được trình bày trong phần tiếp theo. 

---
## 3.2 Case I: Khôi phục initial state khi biết modulus và feedback coefficients

Ta bắt đầu từ trường hợp đơn giản nhất, khi modulus $m$ và toàn bộ các hệ số phản hồi $(c_0,c_1,\dots,c_{n-1})$ đã biết. Phần thông tin chưa biết duy nhất là trạng thái ban đầu của bộ sinh. Vì các high-order truncated digits đã được quan sát, bài toán lúc này được quy về việc khôi phục các low-order bits tương ứng. Nói cách khác, đây là một bài toán tìm nghiệm nguyên nhỏ của một hệ đồng dư tuyến tính, và do đó có thể được xử lý bằng lattice reduction kết hợp với **Kannan's embedding technique**.
### 3.2.1 Thiết lập bài toán

Xét một truncated Fibonacci $\mathbb{Z}/(m)$-LFSR bậc $n$ sinh ra dãy $\underline{a}=(a_i)_{i\ge 0}$ theo hệ thức:
$$
a_{i+n} \equiv c_{n-1}a_{i+n-1} + c_{n-2}a_{i+n-2} + \cdots + c_0a_i \pmod m,
\qquad i=0,1,2,\dots
$$
Trong đó modulus $m$ và các hệ số $c_0,c_1,\dots,c_{n-1}$ đều đã biết. Kẻ tấn công quan sát được một đoạn truncated sequence:
$$
(y_0,y_1,\dots,y_{d-1})
\qquad d>n
$$
Mục tiêu là khôi phục trạng thái ban đầu:
$$
(a_0,a_1,\dots,a_{n-1})
$$
Đặt $k=\lceil \log_2 m \rceil$. Ta giả sử mỗi phần tử được tách thành $a_i = 2^\ell y_i + z_i$, trong đó $y_i$ gồm $h$ high-order bits đã biết, còn $z_i$ là $\ell$ low-order bits chưa biết, với $h+\ell=k$. Khi đó, recover state ban đầu tương đương với recover các biến

$$
(z_0,z_1,\dots,z_{n-1})
$$
Từ recurrence đã biết, ta sẽ xây dựng một hệ đồng dư tuyến tính mà nghiệm đúng chính là các low-order bits này.

> Đây sẽ là bước cuối cùng sau khi modulus và coefficients đã được khôi phục; ở đây ta tách riêng nó thành một trường hợp độc lập để làm rõ bản chất của bài toán state recovery. 

---
### 3.2.2 Xây dựng hệ nghiệm nguyên nhỏ

Ta xét ma trận companion:

$$
Q=
\begin{pmatrix}
0 & 0 & \cdots & 0 & 0 & c_0 \\
1 & 0 & \cdots & 0 & 0 & c_1 \\
0 & 1 & \cdots & 0 & 0 & c_2 \\
\vdots & \vdots & \ddots & \vdots & \vdots & \vdots \\
0 & 0 & \cdots & 1 & 0 & c_{n-2} \\
0 & 0 & \cdots & 0 & 1 & c_{n-1}
\end{pmatrix}
$$

Từ recurrence suy ra rằng:
$$
(a_j,a_{j+1},\dots,a_{j+n-1})
\equiv
(a_0,a_1,\dots,a_{n-1})Q^j
\pmod m
$$

Nếu ký hiệu cột đầu của $Q^j$ là:

$$
(q_{j,0},q_{j,1},\dots,q_{j,n-1})^T
$$

Thì mỗi phần tử của dãy đều có thể biểu diễn theo trạng thái ban đầu theo công thức:

$$
a_j \equiv \sum_{i=0}^{n-1} q_{j,i}a_i \pmod m
$$

Thay $a_i = 2^\ell y_i + z_i$ vào công thức trên, với mọi $j=n,n+1,\dots,d-1$, ta thu được
$$
\sum_{i=0}^{n-1} q_{j,i}z_i - z_j
\equiv
2^\ell
\left(
y_j - \sum_{i=0}^{n-1} q_{j,i}y_i
\right)
\pmod m
$$
Đặt
$$
b_j=
2^\ell
\left(
y_j - \sum_{i=0}^{n-1} q_{j,i}y_i
\right),
$$
Ta nhận được hệ đồng dư tuyến tính:

$$
\sum_{i=0}^{n-1} q_{j,i}z_i - b_j \equiv z_j  \pmod m,
\qquad j=n,n+1,\dots,d-1.
$$

Với $q_{j,i}$ và $b_j$ đã biết, khi này bài toán recover ban đầu state được chuyển thành bài toán tìm một vector nguyên nhỏ:

$$
(z_0,z_1,\dots,z_{d-1})
$$
---
### 3.2.3 Cân bằng các low bits chưa biết

Nếu trực tiếp tìm các $z_i$ trong khoảng $0 \le z_i < 2^\ell$ thì các tọa độ của nghiệm thật đều nhỏ nhưng không đối xứng quanh $0$. Điều này không thuận lợi cho lattice reduction, vì vector đích sẽ bị lệch về một phía. Để khắc phục, ta dịch tâm các biến bằng cách đặt:

$$
\widehat{z}_i = z_i - 2^{\ell - 1}
$$

Khi đó ta có:

$$
-2^{\ell - 1} \le \widehat{z}_i < 2^{\ell - 1}
$$

> Tức là mọi tọa độ của nghiệm đều nằm trong một miền đối xứng quanh $0$ và có cùng cỡ lớn nhất là khoảng $2^{\ell-1}$. Việc cân bằng này làm vector lời giải thật trở nên ngắn hơn, do đó dễ được phát hiện hơn bởi các thuật toán reduction như LLL hoặc BKZ. 

---
### 3.2.4 Khôi phục state bằng Kannan’s Embedding

Sau khi cân bằng, ta áp dụng **Kannan’s embedding technique** để biến bài toán nghiệm nhỏ thành một bài toán shortest vector problem trên một lattice mới. Cụ thể, ta dựng lattice $L_0(m,d)$ với cơ sở có dạng:

$$
L_0(m,d)=
\begin{pmatrix}
2^{\ell-1} & 2^{\ell-1} & \cdots & 2^{\ell-1} & b_n+2^{\ell-1} & \cdots & b_{d-1}+2^{\ell-1} \\
0 & 1 & \cdots & 0 & q_{n,0} & \cdots & q_{d-1,0} \\
0 & 0 & \cdots & 0 & q_{n,1} & \cdots & q_{d-1,1} \\
\vdots & \vdots & \ddots & \vdots & \vdots & & \vdots \\
0 & 0 & \cdots & 1 & q_{n,n-1} & \cdots & q_{d-1,n-1} \\
0 & 0 & \cdots & 0 & m & \cdots & 0 \\
\vdots & \vdots & & \vdots & \vdots & \ddots & \vdots \\
0 & 0 & \cdots & 0 & 0 & \cdots & m
\end{pmatrix}
$$

Ý tưởng của construction này là tạo ra một lattice chứa vector mục tiêu:

$$
v=
\bigl(
-2^{\ell-1},\
\widehat{z}_0,\ \widehat{z}_1\ ,\dots,\ \widehat{z}_{d-1}
\bigr)
$$

Trong đó các tọa độ chính là các low bits đã được dịch tâm. Vì mọi thành phần của $v$ đều có trị tuyệt đối không vượt quá $2^{\ell-1}$, nên ta có cận:

$$
|v| \le 2^{\ell-1}\sqrt{d+1}
$$

> Do đó, nếu số truncated digits $d$ đủ lớn, ta kỳ vọng rằng $v$ sẽ là một vector rất ngắn trong lattice $L_0(m,d)$ và có thể được tìm ra bằng lattice reduction. Vậy ta chọn tham số $d$ như thế nào?
> 
> Theo **bổ đề 1**, ta có chiều dài của vector ngắn nhất trong Lattice $L_0(m,d)$ thỏa mãn công thức:
> $$\lambda_1(L'(m,d)) \approx \sqrt{\frac{d+1}{2\pi e}} (\det L)^{1/(d+1)} = \sqrt{\frac{d+1}{2\pi e}} 2^{\frac{\ell-1}{d+1}} m^{\frac{d-n}{d+1}}$$
> Hay:
>$$2^{\ell-1} \sqrt{d+1} \le \sqrt{\frac{d+1}{2\pi e}} 2^{\frac{\ell-1}{d+1}} m^{\frac{d-n}{d+1}}$$
>Vì vậy để tìm được vector ngắn nhất, ta cần:
>$$d \ge \frac{n \log m + 0.5 \cdot \log 2\pi e}{\log m - (\ell - 1) - 0.5 \cdot \log 2\pi e}$$

Sau khi chạy LLL hoặc BKZ trên lattice $L_0(m,d)$, nếu reduced basis trả về đúng vector mục tiêu hoặc một vector tương đương dấu với nó, ta lấy lại các low bits bằng công thức

$$
z_i = \widehat{z}_i + 2^{\ell-1},
\qquad i=0,1,\dots,d-1
$$

Cuối cùng, từ $a_i = 2^\ell y_i + z_i$ ta khôi phục được các phần tử đầy đủ của dãy, và đặc biệt thu được trạng thái ban đầu

$$
(a_0,a_1,\dots,a_{n-1})
$$

Như vậy, trong trường hợp đã biết modulus và feedback coefficients, lattice attack quy về việc giải một bài toán small integer solution bằng Kannan embedding, rồi suy ra state bằng phép tính trực tiếp. 

---
## 3.3 Case II: Khôi phục feedback coefficients và initial state khi biết modulus

Trong kịch bản này, ta giả sử modulus $m$ đã biết, còn các hệ số phản hồi $c_0,c_1,\dots,c_{n-1}$ và trạng thái ban đầu $(a_0,a_1,\dots,a_{n-1})$ vẫn chưa biết. Khó khăn cốt lõi so với Case I là ta chưa biết recurrence của bộ sinh, nên chưa thể trực tiếp lập hệ phương trình theo các low-order bits để khôi phục state ban đầu. Vì vậy, trước khi nghĩ đến state recovery, ta phải khôi phục lại **quy luật truy hồi** của dãy.

Gọi $f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0$ là đa thức đặc trưng thật của bộ sinh. Vì dãy $\underline a=(a_i)_{i\ge 0}$ được sinh bởi recurrence tương ứng với $f(x)$, nên với mọi $i\ge 0$ ta luôn có:

$$
a_{i+n}-c_{n-1}a_{i+n-1}-\cdots-c_0a_i \equiv 0 \pmod m.
$$

Điều đó có nghĩa là $f(x)$ tự nó đã là một **annihilating polynomial** của dãy. Bây giờ xét một đa thức bất kỳ

$$
F(x)=d_sx^s+d_{s-1}x^{s-1}+\cdots+d_0
$$

mà dãy cũng thỏa mãn, tức là

$$
d_sa_{i+s}+d_{s-1}a_{i+s-1}+\cdots+d_0a_i \equiv 0 \pmod m,
\qquad \forall i\ge 0.
$$

Khi đó $F(x)$ mô tả một recurrence khác nhưng vẫn đúng với chính dãy $\underline a$. Nếu $f(x)$ là recurrence cơ bản của dãy, tức là đa thức đặc trưng tối tiểu sinh ra toàn bộ cấu trúc truy hồi, thì mọi đa thức triệt tiêu khác đều phải chứa $f(x)$ như một ước chung. Nói cách khác, với mỗi annihilating polynomial $F(x)$, ta có thể viết

$$
F(x)=f(x).G(x)
$$

trong $\mathbb Z/(m)[x]$ với một đa thức nào đó $G(x)$.

Từ đây, lý do phải đi tìm các annihilating polynomials trở nên rõ ràng: nếu ta thu được nhiều đa thức

$$
F^{(1)}(x),F^{(2)}(x),\dots
$$

đều triệt tiêu cùng một dãy, thì chúng đều cùng chứa một nhân tử chung là $f(x)$. Do đó, lấy ước chung lớn nhất của chúng là cách để trích xuất recurrence thật của bộ sinh:

$$
\gcd\bigl(F^{(1)}(x),F^{(2)}(x),\dots\bigr)=f(x)
$$


Vì vậy, chiến lược trong Case II không phải là tìm state ngay từ truncated sequence, mà là đi theo ba tầng liên tiếp:

1. Từ truncated sequence $y_i$, dùng lattice reduction để tìm các annihilating polynomials của dãy.
2. Lấy $\gcd$ của các annihilating polynomials đó để khôi phục đa thức đặc trưng $f(x)$, từ đó đọc ra các hệ số $(c_0,c_1,\dots,c_{n-1})$.
3. Khi recurrence đã được khôi phục, bài toán lập tức quay về Case I và ta có thể tiếp tục recover trạng thái ban đầu.

Nhìn theo hướng này, các annihilating polynomials chỉ đóng vai trò trung gian, nhưng lại là mắt xích quyết định: chúng là cầu nối giữa truncated sequence quan sát được và đa thức đặc trưng thật của bộ sinh.

---
### 3.3.1 Thiết lập bài toán

Xét một truncated Fibonacci $\mathbb Z/(m)$-LFSR bậc $n$ sinh ra dãy $\underline a=(a_i)_{i\ge 0}$ theo recurrence

$$
a_{i+n}\equiv c_{n-1}a_{i+n-1}+c_{n-2}a_{i+n-2}+\cdots+c_0a_i \pmod m,
\qquad i=0,1,2,\dots
$$

Trong đó modulus $m$ đã biết, còn các hệ số $(c_0,c_1,\dots,c_{n-1})$ chưa biết. Mỗi phần tử của dãy được viết dưới dạng

$$
a_i = 2^\ell y_i + z_i
$$

Với $y_i$ là high-order truncated digit đã quan sát được và $z_i$ là phần low-order bits bị ẩn, thỏa $0\le z_i<2^\ell$. Ta được cho một đoạn truncated sequence

$$
(y_0,y_1,\dots,y_{N-1})
$$

và cần khôi phục lần lượt các hệ số phản hồi và trạng thái ban đầu. Do modulus đã biết, ta có thể làm việc trực tiếp trong vành $\mathbb Z/(m)$, điều này sẽ cho phép xây dựng các quan hệ triệt tiêu mạnh hơn so với trường hợp chưa biết modulus.

---
### 3.3.2 Tìm annihilating polynomials trên $\mathbb Z/(m)$

Với tham số $r$ và $t$ thỏa mãn $r\ge t >n$ và $r+t-1 \leq N$, đặt:

$$
Y_i=(y_i,y_{i+1},\dots,y_{i+t-1})\in\mathbb Z^t,
\qquad i=0,1,\dots,r-1,
$$

$$
A_i=(a_i,a_{i+1},\dots,a_{i+t-1})\in\mathbb Z^t,
\qquad i=0,1,\dots,r-1.
$$
$$
Z_i=(z_i,z_{i+1},\dots,z_{i+t-1})\in\mathbb Z^t,
\qquad i=0,1,\dots,r-1.
$$

Mục tiêu là tìm một vector nguyên

$$
\eta=(\eta_0,\eta_1,\dots,\eta_{r-1})
$$

sao cho:

$$
\sum_{i=0}^{r-1}\eta_i A_i \equiv 0 \pmod m \quad \quad(*)
$$

> Nếu điều này xảy ra, thì đa thức $F(x)=\eta_{r-1}x^{r-1}+\cdots+\eta_1x+\eta_0$ sẽ là đa thức triệt tiêu (annihilating polynomial) của dãy.

Thay $a_i = 2^\ell y_i + z_i$ vào $(*)$ ta thu được:

$$2^\ell \sum_{i=0}^{r-1}\eta_i Y_i
+
\sum_{i=0}^{r-1}\eta_i Z_i \equiv 0 \pmod m $$

Hay:
$$
2^{\ell} \sum_{i=0}^{r-1} \eta_i \mathbf{Y}_i \equiv -\sum_{i=0}^{r-1} \eta_i \mathbf{Z}_i \pmod{m}
$$

Ta xây dựng lattice

$$
L_{m,y}=
\begin{pmatrix}
mI_t & 0 & 0 & \cdots & 0\\
2^\ell Y_0 & 2^\ell & 0 & \cdots & 0\\
2^\ell Y_1 & 0 & 2^\ell & \cdots & 0\\
\vdots & \vdots & \vdots & \ddots & \vdots\\
2^\ell Y_{r-1} & 0 & 0 & \cdots & 2^\ell
\end{pmatrix}
$$

Với mỗi vector hệ số $\eta$, ta xét vector tương ứng

$$
v_{m,y}
=

\left(
\left[2^\ell\sum_{i=0}^{r-1}\eta_iY_i\right]\bmod m,\
2^\ell\eta_0,\
2^\ell\eta_1\ ,
\dots,\
2^\ell\eta_{r-1}
\right).
$$

Nếu $\eta$ thực sự sinh ra một annihilating polynomial, thì do phần low-order bits bị chặn nhỏ, vector $v_{m,y}$ sẽ có norm nhỏ hơn đáng kể so với một vector lattice ngẫu nhiên. Vì vậy, bằng cách giảm cơ sở của $L_{m,y}$ bằng LLL hoặc BKZ, ta kỳ vọng sẽ thu được nhiều vector ngắn, và từ đó rút ra nhiều annihilating polynomials của dãy.

---
### 3.3.3 Chọn tham số $r$ và $t$

Hai tham số $r$ và $t$ quyết định trực tiếp chất lượng của lattice trên. Nếu chúng quá nhỏ, lattice không đủ thông tin để làm nổi bật các vector triệt tiêu; nếu chúng quá lớn, dimension tăng quá mức khiến lattice reduction trở nên kém hiệu quả. Vì vậy, ta cần một nguyên tắc chọn $r,t$ sao cho vector đích vẫn đủ ngắn so với shortest vector dự kiến của lattice.

Để thấy điều này, ta trước hết xét lattice của các vector hệ số triệt tiêu. Nếu ta giả sử tồn tại một vector ngắn $\eta=(\eta_0,\dots,\eta_{r-1})$ thỏa

$$
\sum_{i=0}^{r-1}\eta_i A_i \equiv 0 \pmod m,
$$

Chiều dài (norm) của $\eta$ được ước lượng xấp xỉ bởi

$$
|\eta| \approx \sqrt{\frac{r}{2\pi e}}. m^{n/r}
$$

Mặt khác, vector tương ứng trong lattice $L_{m,y}$ có độ dài cỡ

$$
|v_{m,y}|
\approx
\sqrt{\frac{r+t}{2\pi e}}. 2^\ell m^{n/r}
$$

Trong khi đó, Gaussian heuristic cho lattice $L_{m,y}$ cho ta xấp xỉ

$$
\lambda_1(L_{m,y})
\approx
\sqrt{\frac{r+t}{2\pi e}}
. m^{\frac{t}{r+t}} 2^{\frac{\ell r}{r+t}}
$$

Để hy vọng vector mục tiêu thực sự nổi bật trong reduced basis, ta cần $|v_{m,y}|$ không lớn hơn $\lambda_1(L_{m,y})$, tức là cần một điều kiện gần đúng kiểu

$$
\frac{1}{r}+\frac{1}{t}
\le
\frac{\log m-\ell}{n\log m}.
$$

Từ đây, nếu muốn tối thiểu hóa tổng số truncated digits cần dùng là $r+t-1$, lựa chọn cân bằng tự nhiên là

$$
r \approx t \approx \frac{2n\log m}{\log m-\ell}.
$$

Điều này cho ta một lower bound thực dụng cho số lượng truncated digits cần thiết. Dù đây chỉ là heuristic, nó cho một chỉ dẫn tốt hơn nhiều so với việc chọn hoàn toàn bằng thử–sai, đồng thời giải thích vì sao trong trường hợp biết modulus, số digits cần dùng giảm mạnh so với trường hợp chưa biết modulus.

---
### 3.3.4 Khôi phục feedback coefficients

Sau khi thu được đủ nhiều đa thức triệt tiêu

$$
F^{(1)}(x),F^{(2)}(x),\dots,
$$

bước tiếp theo là khôi phục đa thức đặc trưng thật của bộ sinh. Như đã trình bày ở Mục 2.1.2, nếu

$$
f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0
$$

là đa thức đặc trưng của dãy, thì $f(x)$ tự nó cũng là một đa thức triệt tiêu. Hơn nữa, trong thiết lập này, mọi đa thức triệt tiêu khác đều chứa $f(x)$ như một nhân tử chung. Nói cách khác, với mỗi annihilating polynomial $F^{(j)}(x)$, ta có thể viết

$$
F^{(j)}(x)=f(x)G^{(j)}(x)
$$

với một đa thức nào đó $G^{(j)}(x)$ trong $\mathbb Z/(m)[x]$.

Nếu $m$ là số nguyên tố, $\mathbb Z/(m)$ là một trường, nên bước này có thể được thực hiện trực tiếp bằng thuật toán Euclid trong $\mathbb F_m[x]$. Cụ thể, đặt

$$
g(x)=\gcd\bigl(F^{(1)}(x),F^{(2)}(x),\dots\bigr),
$$

thì trong trường hợp lý tưởng ta có

$$
g(x)=f(x).
$$

Ngay cả khi một vài đa thức $F^{(j)}(x)$ còn chứa thêm các nhân tử phụ, việc lấy $\gcd$ của nhiều annihilating polynomials khác nhau vẫn sẽ loại bỏ dần các thành phần dư thừa đó và giữ lại phần chung cốt lõi là đa thức đặc trưng thật.

Tuy nhiên, nếu $m$ là hợp số thì không nên viết đơn giản là lấy $\gcd$ trực tiếp trong $(\mathbb Z/(m))[x]$. Lý do là $\mathbb Z/(m)$ không còn là trường, và khi $m$ chứa lũy thừa nguyên tố $p^e$, các hệ số của $F^{(j)}(x)$ có thể không khả nghịch modulo $p^e$. Khi đó thuật toán Euclid trên $\mathbb Z/(p^e)[x]$ có thể gặp trở ngại. Cách xử lý của ta là tách $m$ thành các lũy thừa nguyên tố rồi khôi phục $f(x)$ theo từng thành phần.

Giả sử

$$
m=p_1^{e_1}p_2^{e_2}\cdots p_s^{e_s}.
$$

Ở đây ta giả sử factorization của $m$ đã biết hoặc có thể tính được. Giả thiết này cho phép ta chuyển bài toán trên $\mathbb Z/(m)$ thành các bài toán nhỏ hơn trên từng thành phần prime-power.

Theo Chinese Remainder Theorem, để khôi phục $f(x)$ modulo $m$, chỉ cần khôi phục lần lượt

$$
f(x)\bmod p_1^{e_1},\quad
f(x)\bmod p_2^{e_2},\quad \dots,\quad
f(x)\bmod p_s^{e_s},
$$

rồi ghép các hệ số lại modulo $m$.

Với mỗi prime factor $p=p_j$, trước hết ta reduce các annihilating polynomials modulo $p$:

$$
F^{(1)}(x)\bmod p,\ F^{(2)}(x)\bmod p,\ \dots
$$

và lấy $\gcd$ trong trường $\mathbb F_p[x]$. Sau khi chuẩn hóa monic, ta thu được

$$
f_1(x)=f(x)\bmod p.
$$

Nếu $e_j=1$ thì bước này đã đủ. Nếu $e_j>1$, ta lift từ modulo $p$ lên modulo $p^{e_j}$ theo từng lớp $p$-adic. Viết

$$
f(x)= [f]_0 + [f]_1p+\cdots+[f]_{e_j-1}p^{e_j-1},
$$

trong đó mỗi $[f]_u\in\mathbb F_p[x]$ và $[f]_0=f(x)\bmod p$. Tương tự, với mỗi annihilating polynomial ta có

$$
F^{(i)}(x)=f(x)G^{(i)}(x)\pmod{p^{e_j}}.
$$

Giả sử đã biết $f(x)\bmod p^{u}$ và $G^{(i)}(x)\bmod p^{u}$ với $u<e_j$. Để lift lên modulo $p^{u+1}$, ta xét phần sai khác

$$
D_u^{(i)}(x)=
\frac{
F^{(i)}(x)\bmod p^{u+1}
-
\bigl(f(x)\bmod p^u\bigr)\bigl(G^{(i)}(x)\bmod p^u\bigr)
}{p^u}
\pmod p.
$$

Khi đó $D_u^{(i)}(x)$ thỏa quan hệ tuyến tính trên $\mathbb F_p[x]$:

$$
D_u^{(i)}(x)
\equiv
[f]_0 [G^{(i)}]_u + [G^{(i)}]_0 [f]_u
\pmod p.
$$

Nếu $\gcd([f]_0,[G^{(i)}]_0)=1$, ta có thể dùng Extended Euclidean Algorithm trên $\mathbb F_p[x]$ để tính nghịch đảo của $[G^{(i)}]_0$ modulo $[f]_0$, từ đó suy ra $[f]_u$. Nếu điều kiện nghịch đảo không thỏa với một $F^{(i)}$, ta chọn một annihilating polynomial khác. Trong thực nghiệm, điều kiện này thường thỏa khi $f(x)\bmod p$ là irreducible.

Lặp lại quá trình này với $u=1,2,\dots,e_j-1$, ta thu được $f(x)\bmod p_j^{e_j}$. Cuối cùng, dùng CRT trên từng hệ số để ghép các đa thức

$$
f(x)\bmod p_1^{e_1},\dots,f(x)\bmod p_s^{e_s}
$$

thành $f(x)\bmod m$.

Sau khi $f(x)$ đã được xác định dưới dạng

$$
f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0,
$$

ta đọc trực tiếp được các hệ số phản hồi

$$
(c_0,c_1,\dots,c_{n-1}).
$$

Như vậy, bài toán chưa biết coefficients đã được đưa về bài toán đã biết coefficients, và từ thời điểm này trở đi ta có thể quay lại đúng quy trình của Case I để khôi phục trạng thái ban đầu.

---
### 3.3.5 Quy về state recovery

Một khi các hệ số phản hồi đã được xác định, toàn bộ recurrence của bộ sinh đã được biết, và bài toán lập tức quay về đúng với Case I. Cụ thể, ta sử dụng recurrence vừa khôi phục để biểu diễn các phần tử về sau theo trạng thái đầu, từ đó xây dựng một hệ đồng dư tuyến tính theo các low-order bits $z_i$. Sau đó, như trong Case I, ta dịch tâm các biến ẩn, áp dụng Kannan embedding để đưa bài toán nghiệm nhỏ về một bài toán SVP trên lattice, và dùng lattice reduction để recover lại các $z_i$.

Cuối cùng, từ công thức

$$
a_i = 2^\ell y_i + z_i
$$

ta suy ra được các phần tử đầy đủ của trạng thái ban đầu

$$
(a_0,a_1,\dots,a_{n-1})
$$

Vì vậy, trong Case II, phần khó thực sự không còn nằm ở state recovery, mà nằm ở chỗ dựng được đủ nhiều annihilating polynomials chất lượng cao để khôi phục recurrence thật.

---
## 3.4 Case III: Khôi phục toàn bộ tham số khi chưa biết modulus và feedback coefficients

Trong trường hợp tổng quát nhất, ta chỉ biết truncated sequence $(y_0,y_1,\dots,y_{N-1})$, còn cả modulus $m$, các hệ số phản hồi $(c_0,c_1,\dots,c_{n-1})$ và trạng thái ban đầu $(a_0,a_1,\dots,a_{n-1})$ đều chưa biết. Dãy đầy đủ $\underline a=(a_i)_{i\ge 0}$ được giả sử sinh bởi một Fibonacci $\mathbb Z/(m)$-LFSR bậc $n$ thỏa

$$
a_{i+n}\equiv c_{n-1}a_{i+n-1}+c_{n-2}a_{i+n-2}+\cdots+c_0a_i \pmod m,
\qquad i\ge 0
$$

Mỗi phần tử của dãy được viết dưới dạng

$$
a_i=2^\ell y_i+z_i,
\qquad 0\le z_i<2^\ell
$$

Mục tiêu của ta là khôi phục lần lượt modulus $m$, đa thức đặc trưng

$$
f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0
$$

và cuối cùng là trạng thái ban đầu $(a_0,\dots,a_{n-1})$.

Khác với Case II, ở đây ta chưa thể làm việc trực tiếp trong $\mathbb Z/(m)$, vì chính modulus $m$ vẫn còn là một ẩn số. Tuy nhiên, mục tiêu trung gian của bài toán vẫn không thay đổi: ta vẫn cần tìm ra đủ nhiều **annihilating polynomials** của dãy. Lý do là, như đã thảo luận ở các mục trước, nếu thu được các đa thức triệt tiêu

$$
F^{(1)}(x),F^{(2)}(x),\dots,
$$

thì chúng chứa thông tin về cả modulus và characteristic polynomial. Với modulus chưa biết, ta dùng resultants để khôi phục $m$ trước; sau đó mới khôi phục $f(x)$ bằng quy trình của Case II. Nếu $m$ là hợp số, bước khôi phục $f(x)$ phải được thực hiện theo từng lũy thừa nguyên tố rồi ghép lại bằng CRT, thay vì lấy $\gcd$ trực tiếp trong $(\mathbb Z/(m))[x]$.

> Nhưng, khó khăn thực sự của Case III không nằm ở bước cuối cùng là recover state, mà nằm ở bước đầu tiên: **làm thế nào tìm được các annihilating polynomials khi chưa biết modulus**.

Ý tưởng để vượt qua trở ngại này là thay vì làm việc trực tiếp với $m$, ta sẽ khai thác việc nếu **chênh lệch** giữa $m$ và $2^k$ đủ nhỏ, cụ thể:
$$
\Delta_m=2^k-m<2^\ell
$$
Với $k=\lceil \log_2 m\rceil,\ m=2^k-\Delta_m$ thì ta có thể thay việc làm việc modulo $m$ bằng một bài toán gần tương đương modulo $2^k$, hay chính xác hơn là modulo $2^h$ với $k=h+\ell$.  Đây là quan sát then chốt cho phép ta tiếp tục tìm annihilating polynomials ngay cả khi modulus chưa biết.

Sau khi thu được đủ nhiều annihilating polynomials thông qua LLL/BKZ, bước tiếp theo là khôi phục modulus $m$. Nhắc lại theo **Định lý 1**, nếu $F^{(i)}(x)$ và $F^{(j)}(x)$ là hai annihilating polynomials của cùng một primitive sequence bậc $n$, thì ta có

$$
m^n \mid R\bigl(F^{(i)}(x),F^{(j)}(x)\bigr).
$$

Điều này có nghĩa là mỗi resultant $R_{ij}=R\bigl(F^{(i)}(x),F^{(j)}(x)\bigr)$ đều là bội của $m^n$, do đó nếu thu được đủ nhiều annihilating polynomials, ta có thể tính nhiều resultants khác nhau rồi lấy GCD của các resultant khác $0$. Trong trường hợp lý tưởng, GCD này bằng đúng $m^n$:

$$
\gcd(R_{12},R_{13},\dots)=m^n.
$$

Từ đó suy ra $m$. Trong thực nghiệm, GCD có thể chứa thêm thừa số phụ, nên ta chọn ứng viên $m$ bằng cách factor GCD hoặc kiểm tra các ước có độ dài bit phù hợp với $k=h+\ell$. Có $m$ thì bài toán của ta quay về Case II.

Từ cách nhìn đó, toàn bộ Case III được chia thành ba bước:

1. Từ truncated sequence, dựng lattice để tìm các annihilating polynomials;
2. Từ các annihilating polynomials, recover modulus bằng resultants;
3. Sau khi đã có $m$, recover đa thức đặc trưng bằng quy trình của Case II: nếu $m$ nguyên tố thì lấy $\gcd$ trên $\mathbb F_m[x]$, còn nếu $m$ hợp số thì xử lý theo factorization, $p$-adic lifting và CRT. Cuối cùng quay về bài toán state recovery của Case I.
---

### 3.4.1 Thiết lập bài toán

Mục tiêu trung gian của case này vẫn giống như ở các phần trước: ta cần thu được đủ nhiều annihilating polynomials

$$
F(x)=\eta_{r-1}x^{r-1}+\cdots+\eta_1x+\eta_0
$$

Khó khăn mới ở đây là ta chưa biết modulus $m$, nên không thể trực tiếp dựng lattice trên $\mathbb Z/(m)$ như trong Case II. Để xử lý điều này, ta khai thác việc $m$ nằm gần một lũy thừa của $2$. Đặt

$$
k=\lceil \log_2 m\rceil,
\qquad
h = k-\ell.
$$

Khi đó ta có thể viết

$$
m = 2^k-\Delta_m = 2^{h+\ell}-\Delta_m,
$$

trong đó

$$
\Delta_m = 2^k-m.
$$

Trong trường hợp thuận lợi, ta giả sử

$$
0\le \Delta_m < 2^\ell.
$$

Tiếp theo, ta xét các cửa sổ trượt độ dài $t$ của dãy truncated và dãy đầy đủ:

$$
Y_i=(y_i,y_{i+1},\dots,y_{i+t-1})\in \mathbb Z^t,
\qquad i=0,1,\dots,r-1,
$$

$$
A_i=(a_i,a_{i+1},\dots,a_{i+t-1})\in \mathbb Z^t,
\qquad i=0,1,\dots,r-1.
$$

Ta cần tìm một vector hệ số:

$$
\eta=(\eta_0,\eta_1,\dots,\eta_{r-1})\in \mathbb Z^r
$$

sao cho:

$$
\sum_{i=0}^{r-1}\eta_i A_i \equiv 0 \pmod m.
$$

Khi này tồn tại một vector $\mathbf K$:

$$
\mathbf K=(K_0,K_1,\dots,K_{t-1})\in \mathbb Z^t
$$

sao cho

$$
\sum_{i=0}^{r-1}\eta_i A_i = \mathbf K\cdot m
$$

Khi điều kiện này đúng, đa thức

$$
F(x)=\eta_{r-1}x^{r-1}+\cdots+\eta_1x+\eta_0
$$

sẽ là một annihilating polynomial của dãy. Do đó, toàn bộ bài toán trong Section này được quy về việc tìm các vector hệ số $\eta$ từ $Y_i$, mặc dù modulus $m$ chưa được biết chính xác.

---

### 3.4.2 Tìm annihilating polynomials từ truncated outputs

Nếu vector hệ số $\eta=(\eta_0,\eta_1,\dots,\eta_{r-1})\in \mathbb Z^r$ là một annihilating polynomial thì ta có:

$$
\sum_{i=0}^{r-1}\eta_i A_i \equiv 0 \pmod m
$$

Tồn tại một vector $\mathbf K=(K_0,K_1,\dots,K_{t-1})\in\mathbb Z^t$ sao cho:

$$
\sum_{i=0}^{r-1}\eta_i A_i = \mathbf K m
$$
Với $a_i = 2^\ell y_i + z_i$ với $0\le z_i<2^\ell$, ta có:
$$
A_i = 2^\ell Y_i + Z_i,
$$

> Trong đó $Y_i=(y_i,y_{i+1},\dots,y_{i+t-1})$ và $Z_i=(z_i,z_{i+1},\dots,z_{i+t-1}).$

Thay vào đẳng thức trên, ta được

$$
\sum_{i=0}^{r-1}\eta_i(2^\ell Y_i+Z_i)=\mathbf K m,
$$

hay:

$$
2^\ell \sum_{i=0}^{r-1}\eta_iY_i + \sum_{i=0}^{r-1}\eta_iZ_i = \mathbf K m.
$$
Vì chưa biết $m$, ta viết nó dưới dạng:

$$
m = 2^{h+\ell}-\Delta_m,
$$

> Ta giả sử $0\le \Delta_m < 2^\ell.$

Thay biểu thức của $m$ vào phương trình trên, ta được

$$
2^\ell \sum_{i=0}^{r-1}\eta_iY_i\ + \sum_{i=0}^{r-1}\eta_iZ_i=\mathbf K\ (2^{h+\ell}-\Delta_m)
$$

Khai triển vế phải:

$$
2^\ell \sum_{i=0}^{r-1}\eta_iY_i + \sum_{i=0}^{r-1}\eta_iZ_i=
2^{h+\ell}\mathbf K - \mathbf K\Delta_m
$$

Chuyển vế:

$$
2^\ell \sum_{i=0}^{r-1}\eta_iY_i=2^{h+\ell}\mathbf K - \left(\sum_{i=0}^{r-1}\eta_iZ_i + \mathbf K\Delta_m\right)
$$

Tách phần bội của $2^\ell$ rồi chia hai vế cho $2^\ell$, ta được:

$$
\sum_{i=0}^{r-1}\eta_iY_i=2^h \mathbf K-
\frac{\sum_{i=0}^{r-1}\eta_iZ_i + \mathbf K\Delta_m}{2^\ell}
$$

Lấy modulo $2^h$, ta thu được:

$$
\sum_{i=0}^{r-1}\eta_iY_i
\equiv-
\frac{\sum_{i=0}^{r-1}\eta_iZ_i + \mathbf K\Delta_m}{2^\ell}
\pmod{2^h}
$$

Đây là công thức quan trọng nhất của bước này. Nó cho thấy rằng nếu $\eta$ là một vector ngắn, thì kết quả của phép tính

$$
\sum_{i=0}^{r-1}\eta_iY_i \bmod 2^{h}
$$

sẽ không lớn, vì vế phải được tạo bởi các low-order bits của $z_i$ và $\Delta_m$ đều nhỏ hơn $2^\ell$.

Từ đây, ta xây dựng Lattice

$$
L_{h, y} = \begin{pmatrix}
2^{h} I_t & \mathbf{0} & \mathbf{0} & \cdots & \mathbf{0} \\
\mathbf{Y}_0 & 1 & 0 & \cdots & 0 \\
\mathbf{Y}_1 & 0 & 1 & \cdots & 0 \\
\vdots & \vdots & \vdots & \ddots & \vdots \\
\mathbf{Y}_{r-1} & 0 & 0 & \cdots & 1
\end{pmatrix}
$$

Mục đích là để nhúng vector

$$
v_{h,y}=
\left(
\left[\sum_{i=0}^{r-1}\eta_iY_i\right]\bmod 2^h,\
\eta_0,\ \eta_1 \ ,\dots,\ \eta_{r-1}
\right)
$$

vào lattice này. Vì vậy, nếu $\eta$ là một vector sinh ra annihilating polynomial thật, thì $v_{h,y}$ sẽ là một vector ngắn trong lattice này. Khi đó, ta có thể áp dụng LLL hoặc BKZ lên $L_{h,y}$ để tìm các vector ngắn và mong đợi rằng các annihilating polynomials sẽ là các vector ngắn đó.

Để chọn tham số $r$ và $t$, ta sử dụng **Gaussian heuristic**. Nếu $\eta$ là một vector ngắn mong muốn, ta ước lượng

$$
|\eta|
\approx
\sqrt{\frac{r}{2\pi e}}\cdot  m^{n/r}
$$

Khi các tọa độ của vector đích được cân bằng, ta kỳ vọng

$$
|v_{h,y}|
\approx
\sqrt{\frac{r+t}{r}} \cdot |\eta|
\approx
\sqrt{\frac{r+t}{2\pi e}} \cdot m^{n/r}
$$

Mặt khác, theo bổ đề 1 chiều dài của vector ngắn nhất trong lattice $L_{h,y}$ sẽ xấp xỉ:

$$
\lambda_1(L_{h,y})
\approx
\sqrt{\frac{r+t}{2\pi e}} \cdot 2^{\frac{h t}{r+t}}
$$

Vì vậy để vector mong muốn xuất hiện trong cơ sở mới, ta cần:

$$
|v_{h,y}|\lesssim \lambda_1(L_{h,y})
$$

tức:

$$
\sqrt{\frac{r+t}{2\pi e}} \cdot m^{n/r} \le \sqrt{\frac{r+t}{2\pi e}} \cdot 2^{\frac{h t}{r+t}}
$$

Lấy logarit, ta thu được điều kiện

$$
\frac{1}{r}+\frac{1}{t}\le \frac{h}{n\log m}
$$

Lựa chọn cân bằng tự nhiên là

$$
r=t=\left\lceil \frac{2n\log m}{h}\right\rceil
$$

Khi đó số truncated digits cần thiết xấp xỉ

$$
2\left\lceil \frac{2n\log m}{h}\right\rceil - 1
$$

---

### 3.4.3 Khôi phục modulus bằng resultants

Giả sử từ bước trước ta đã thu được đủ nhiều annihilating polynomials

$$
F^{(1)}(x),F^{(2)}(x),\dots.
$$

Theo Định lý 1, kết quả resultant không yêu cầu $m$ phải là số nguyên tố. Nếu $f(x)$ là đa thức tối tiểu bậc $n$ của dãy và các điều kiện tối tiểu modulo các prime factors của $m$ được thỏa mãn, thì với mọi cặp annihilating polynomials $F^{(i)}(x)$ và $F^{(j)}(x)$ ta có

$$
m^n \mid R\left(F^{(i)}(x),F^{(j)}(x)\right).
$$

Đặt

$$
R_{ij}=R\left(F^{(i)}(x),F^{(j)}(x)\right).
$$

Với các resultant khác $0$, ta tính

$$
G=\gcd\bigl(|R_{ij}|:R_{ij}\ne0\bigr).
$$

Khi các annihilating polynomials đều hợp lệ, $G$ luôn chứa $m^n$ như một nhân tử:

$$
m^n\mid G.
$$

Trong trường hợp lý tưởng, các thừa số phụ của các resultant không có ước chung đáng kể, nên

$$
G=m^n.
$$

Khi đó modulus được suy ra bởi

$$
m=\sqrt[n]{G}.
$$

Trong thực nghiệm, $G$ đôi khi có dạng

$$
G=m^n\cdot u
$$

với một thừa số phụ $u$. Khi đó ta không nên lấy căn bậc $n$ một cách máy móc. Thay vào đó, ta factor $G$ hoặc kiểm tra các ước ứng viên có độ dài bit phù hợp với $k=h+\ell$, rồi chọn $m$ sao cho $m^n$ chia hết tất cả các resultant khác $0$. Sau khi có ứng viên $m$, ta có thể kiểm chứng bằng cách tiếp tục recover coefficients và state; ứng viên sai thường sẽ thất bại ở bước kiểm tra recurrence.

Điểm quan trọng là bước recover modulus bằng resultant vẫn áp dụng cho $m$ hợp số. Việc $m$ có nguyên tố hay không chỉ ảnh hưởng đến bước kế tiếp: khôi phục characteristic polynomial trên $\mathbb Z/(m)$.

---

### 3.4.4 Khôi phục feedback coefficients

Sau khi đã biết $m$, bài toán lập tức quay về đúng tinh thần của Case II. Ta reduce các annihilating polynomials đã thu được modulo $m$:

$$
F^{(i)}(x)\mapsto F^{(i)}(x)\bmod m.
$$

Nếu $m$ là số nguyên tố, ta làm việc trong trường $\mathbb F_m[x]$ và lấy

$$
g(x)=\gcd\bigl(F^{(1)}(x),F^{(2)}(x),\dots\bigr).
$$

Trong trường hợp lý tưởng,

$$
g(x)=f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0.
$$

Nếu $m$ là hợp số, ta không lấy $\gcd$ trực tiếp trên $(\mathbb Z/(m))[x]$. Thay vào đó, ta factor

$$
m=p_1^{e_1}p_2^{e_2}\cdots p_s^{e_s},
$$

rồi áp dụng lại quy trình đã mô tả ở Case II:

1. Reduce các annihilating polynomials modulo từng $p_j$ và lấy $\gcd$ trong $\mathbb F_{p_j}[x]$ để thu $f(x)\bmod p_j$.
2. Lift $f(x)\bmod p_j$ lên $f(x)\bmod p_j^{e_j}$ theo từng lớp $p_j$-adic.
3. Ghép các kết quả $f(x)\bmod p_j^{e_j}$ bằng Chinese Remainder Theorem để thu $f(x)\bmod m$.

Sau khi có

$$
f(x)=x^n-c_{n-1}x^{n-1}-\cdots-c_0,
$$

ta đọc trực tiếp các hệ số phản hồi

$$
(c_0,c_1,\dots,c_{n-1}).
$$

---

### 3.4.5 Khôi phục initial state

Khi cả $m$ và $f(x)$ đã được khôi phục, bài toán còn lại trùng đúng với Case I.

Từ recurrence đã biết, ta lập được hệ đồng dư tuyến tính theo các $z_i$:

$$
\sum_{i=0}^{n-1} q_{j,i} z_i - z_j \equiv b_j \pmod m,
\qquad j=n,\dots,d-1.
$$

Cân bằng các biến:

$$
\widehat z_i = z_i - 2^{\ell-1}.
$$

Khi đó

$$
-2^{\ell-1}\le \widehat z_i < 2^{\ell-1}.
$$

Áp dụng **Kannan embedding method**, ta xây dựng một lattice chứa vector mục tiêu

$$
v=
\bigl(
-2^{\ell-1},
\widehat z_0,\widehat z_1,\dots,\widehat z_{d-1}
\bigr),
$$

và vector này sẽ là một vector ngắn. Sau khi giảm cơ sở bằng LLL hoặc BKZ, ta recover được các $\widehat z_i$, rồi suy ra

$$
z_i=\widehat z_i+2^{\ell-1},
$$

và cuối cùng

$$
a_i=2^\ell y_i+z_i.
$$

Do đó ta khôi phục được trạng thái ban đầu

$$
(a_0,a_1,\dots,a_{n-1}).
$$

> Đến đây, ba trường hợp tấn công đã tạo thành một bức tranh hoàn chỉnh: khi biết dần ít tham số hơn, ta bổ sung thêm các bước lattice, polynomial GCD, resultants, lifting và CRT để khôi phục lại cấu trúc tuyến tính bị che giấu. Vì vậy, thay vì đi vào một challenge cụ thể, phần cuối báo cáo sẽ tổng kết lại các ý tưởng chính, các giả thiết cần nhớ và bài học an toàn rút ra từ toàn bộ phương pháp.

---
# 4. Kết luận

Báo cáo này bắt đầu từ một câu hỏi tưởng như khá tự nhiên: nếu một Fibonacci LFSR trên $\mathbb Z/(m)$ chỉ để lộ high-order bits, còn low-order bits bị cắt bỏ, thì phần thông tin còn lại có đủ để dự đoán dãy hay không? Câu trả lời là có, miễn là ta có đủ nhiều output liên tiếp và biết cách khai thác cấu trúc tuyến tính còn sót lại trong các high bits.

Điểm mấu chốt là phép truncate không phá hủy recurrence. Nó chỉ biến mỗi phần tử đầy đủ thành

$$
a_i=2^\ell y_i+z_i,\qquad 0\le z_i<2^\ell,
$$

trong đó $y_i$ đã biết và $z_i$ là một ẩn nhỏ. Từ góc nhìn lattice, các $z_i$ không phải nhiễu hoàn toàn ngẫu nhiên; chúng là các biến nhỏ bị ràng buộc bởi cùng một recurrence tuyến tính. Nhờ đó, bài toán dự đoán truncated LFSR có thể được đưa về các bài toán tìm vector ngắn hoặc nghiệm nguyên nhỏ.

Ba kịch bản chính trong báo cáo tạo thành một pipeline tự nhiên. Khi modulus và coefficients đã biết, ta dùng Kannan embedding để recover các low bits và trạng thái ban đầu. Khi modulus đã biết nhưng coefficients chưa biết, ta tìm các annihilating polynomials rồi trích xuất characteristic polynomial; với prime modulus, việc này được thực hiện bằng GCD trong $\mathbb F_m[x]$, còn với composite modulus, ta xử lý qua prime powers và ghép lại bằng CRT. Khi modulus cũng chưa biết nhưng nằm gần một power of two, ta dựng lattice trực tiếp từ các high bits để tìm annihilating polynomials, rồi dùng resultants để khôi phục modulus.

Tuy vậy, các phương pháp trong báo cáo vẫn dựa trên một số điều kiện quan trọng. Ta cần một đoạn output liên tiếp đủ dài, không có noise, và các tham số lattice phải được chọn đủ tốt để vector đúng nổi bật sau reduction. Trong bước rewind, hệ số $c_0$ cần khả nghịch modulo $M$. Với composite modulus, việc recover coefficients cũng đòi hỏi xử lý cẩn thận hơn so với trường hợp prime, vì polynomial arithmetic trên $\mathbb Z/(m)$ không còn là arithmetic trên một field.

Bài học an toàn rút ra là: truncate output không tự động biến một bộ sinh tuyến tính thành an toàn. Nếu PRNG vẫn giữ cấu trúc tuyến tính trên một residue ring và attacker thu được đủ nhiều high-order bits, thì phần low-order bits bị ẩn có thể trở thành một bài toán small-root/lattice hơn là một lớp bảo vệ thực sự. Muốn chống lại kiểu tấn công này, thiết kế cần phá cấu trúc tuyến tính quan sát được, giới hạn số mẫu rò rỉ trên cùng một state, hoặc sử dụng các cơ chế sinh số giả ngẫu nhiên có bảo đảm mật mã mạnh hơn.
