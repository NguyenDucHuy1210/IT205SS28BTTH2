from abc import ABC, abstractmethod


class BaseLesson(ABC):
    """
    Abstract Base Class đóng vai trò bộ khung chuẩn cho mọi bài học trên hệ thống LMS.
    """
    platform_name = "Rikkei Academy LMS"
    base_completion_points = 10  # Điểm kinh nghiệm cơ bản

    def __init__(self, lesson_code: str, lesson_title: str):
        if not self.validate_lesson_code(lesson_code):
            raise ValueError("Mã bài học không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng LMS.")
            
        self._lesson_code = lesson_code
        self.lesson_title = lesson_title
        self.__duration_minutes = 0

    @property
    def lesson_code(self) -> str:
        return self._lesson_code

    @property
    def lesson_title(self) -> str:
        return self._lesson_title

    @lesson_title.setter
    def lesson_title(self, title: str):
        """Setter tự động chuẩn hóa chuỗi tên in hoa và xóa khoảng trắng thừa"""
        self._lesson_title = " ".join(title.strip().split()).upper()

    @property
    def duration_minutes(self) -> int:
        """@property bảo vệ thời lượng bài học, chỉ cho phép đọc, không có setter trực tiếp"""
        return self.__duration_minutes
    def _set_duration_minutes(self, minutes: int):
        if minutes <= 0:
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0.")
        self.__duration_minutes = int(minutes)

    @abstractmethod
    def calculate_completion_score(self) -> float:
        """Phương thức trừu tượng bắt buộc các lớp con triển khai logic tính điểm"""
        pass

    @abstractmethod
    def update_content(self, new_data):
        """Phương thức trừu tượng bắt buộc các lớp con triển khai logic cập nhật thông số"""
        pass
    def __add__(self, other) -> int:
        """Nạp chồng toán tử cộng (+): Cộng dồn thời lượng (duration_minutes) của hai bài học bất kỳ"""
        if not isinstance(other, BaseLesson):
            return NotImplemented
        return self.duration_minutes + other.duration_minutes

    def __lt__(self, other) -> bool:
        """Nạp chồng toán tử so sánh nhỏ hơn (<): So sánh thời lượng giữa 2 bài học"""
        if not isinstance(other, BaseLesson):
            return NotImplemented
        return self.duration_minutes < other.duration_minutes
    @staticmethod
    def validate_lesson_code(lesson_code: str) -> bool:
        """@staticmethod kiểm tra mã bài học đầu vào: phải đúng 10 ký tự và bắt đầu bằng LMS"""
        return isinstance(lesson_code, str) and len(lesson_code) == 10 and lesson_code.startswith("LMS")

    @classmethod
    def update_base_points(cls, new_points: int):
        """@classmethod cập nhật điểm kinh nghiệm cơ bản áp dụng cho toàn bộ bài học trên hệ thống"""
        cls.base_completion_points = new_points
      
class VideoLesson(BaseLesson):
    """Lớp quản lý các bài học dạng video bài giảng lý thuyết"""
    def __init__(self, lesson_code: str, lesson_title: str, video_quality: str = "1080p"):
        super().__init__(lesson_code, lesson_title)
        self.video_quality = video_quality
        self.view_count = 0

    def calculate_completion_score(self) -> float:
        """Điểm hoàn thành = base_completion_points + (duration_minutes * 0.5)"""
        return self.base_completion_points + (self.duration_minutes * 0.5)

    def update_content(self, new_data):
        """Cập nhật độ phân giải video hoặc cập nhật các thông số liên quan"""
        if isinstance(new_data, str):
            self.video_quality = new_data
        elif isinstance(new_data, dict) and "video_quality" in new_data:
            self.video_quality = new_data["video_quality"]

    def play_video(self):
        """Giả lập học viên nhấn xem bài học, tự động tăng view_count thêm 1"""
        self.view_count += 1


class CodingChallenge(BaseLesson):
    """Lớp quản lý các bài tập thực hành viết mã nguồn lập trình"""
    def __init__(self, lesson_code: str, lesson_title: str, number_of_testcases: int = 5, difficulty_multiplier: float = 1.5):
        super().__init__(lesson_code, lesson_title)
        self.number_of_testcases = int(number_of_testcases)
        self.difficulty_multiplier = float(difficulty_multiplier)

    def calculate_completion_score(self) -> float:
        """Điểm hoàn thành = base_completion_points * number_of_testcases * difficulty_multiplier"""
        return self.base_completion_points * self.number_of_testcases * self.difficulty_multiplier

    def update_content(self, new_data):
        """Thay đổi hoặc bổ sung thêm số lượng testcase cho bài tập (Bẫy 2: Chống số <= 0)"""
        try:
            num = int(new_data)
            if num <= 0:
                raise ValueError()
            self.number_of_testcases = num
        except (ValueError, TypeError):
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0.")


class HybridAssessment(VideoLesson, CodingChallenge):
    """
    Dòng bài học lai cao cấp (Bài kiểm tra cuối module).
    Đảm bảo cấu trúc kế thừa tuân thủ đúng chuỗi phân cấp MRO của Python.
    """
    def __init__(self, lesson_code: str, lesson_title: str):
        super().__init__(lesson_code, lesson_title)
        CodingChallenge.__init__(self, lesson_code, lesson_title)

    def calculate_completion_score(self) -> float:
        """Tích hợp cơ chế tính điểm của cả VideoLesson và CodingChallenge"""
        video_score = VideoLesson.calculate_completion_score(self)
        coding_score = self.base_completion_points * self.number_of_testcases * self.difficulty_multiplier
        return video_score + coding_score - self.base_completion_points # Trừ bớt 1 lần base points bị lặp

    def update_content(self, new_data):
        """Ưu tiên cập nhật số lượng testcase theo nhánh phân hệ lập trình"""
        CodingChallenge.update_content(self, new_data)
      
class AWSS3StorageService:
    def upload_lesson(self, lesson: BaseLesson):
        print("[Hệ thống AWS S3]: Đang khởi tạo luồng băng thông kết nối tới LMS...")
        print("Xác thực dịch vụ bằng Duck Typing thành công!")
        print(f"Hệ thống lưu trữ đám mây đã upload toàn bộ tài nguyên của bài học {lesson.lesson_code} lên cụm máy chủ an toàn.")


class GoogleCloudStorageService:
    def upload_lesson(self, lesson: BaseLesson):
        print("[Hệ thống Google Cloud]: Kết nối API đồng bộ dữ liệu đám mây...")
        print("Xác thực dịch vụ bằng Duck Typing thành công!")
        print(f"Hệ thống lưu trữ đám mây đã upload toàn bộ tài nguyên của bài học {lesson.lesson_code} lên cụm máy chủ an toàn.")


def sync_to_cloud(cloud_service, lesson: BaseLesson):
    """
    Hàm toàn cục độc lập thể hiện tính đa hình linh hoạt qua Duck Typing.
    Bẫy 4: Bắt lỗi AttributeError nếu đối tượng truyền vào không sở hữu hàm upload_lesson.
    """
    if not hasattr(cloud_service, "upload_lesson"):
        raise AttributeError("Dịch vụ lưu trữ đám mây không hợp lệ hoặc chưa ký kết chứng chỉ API liên thông.")
    cloud_service.upload_lesson(lesson)
      
def main():
    lessons = []
    current_lesson = None

    try:
        mock1 = VideoLesson("LMS0099999", "KHOI TAO FRAMEWORK")
        mock1._set_duration_minutes(60)
        lessons.append(mock1)
    except Exception:
        pass

    while True:
        print("\n===== RIKKEI ACADEMY LMS SIMULATOR PRO =====")
        print("1. Khởi tạo bài học mới (Chọn loại bài học nội dung)")
        print("2. Xem thông tin bài học & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Cập nhật thời lượng & Nội dung bài học (Tính đa hình)")
        print("4. Xem chi tiết điểm thưởng hoàn thành bài học")
        print("5. Kiểm tra gộp thời lượng & So sánh độ dài bài học (Overloading)")
        print("6. Đồng bộ bài giảng lên Nền tảng Đám mây (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI BÀI HỌC KHỞI TẠO ---")
            print("1. Video Lesson (Bài học Video Lý Thuyết)")
            print("2. Coding Challenge (Bài tập Thực Hành Code)")
            print("3. Hybrid Assessment (Bài Kiểm Tra Tổng Hợp)")
            type_choice = input("Chọn loại bài học (1-3): ").strip()
            
            code = input("Nhập mã bài học 10 ký tự: ").strip()
            if not BaseLesson.validate_lesson_code(code):
                print("Mã bài học không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng LMS.")
                continue
                
            title = input("Nhập tiêu đề bài học: ")
            
            try:
                if type_choice == "1":
                    current_lesson = VideoLesson(code, title)
                    current_lesson._set_duration_minutes(45) # Mồi mặc định để hiển thị đồng bộ mẫu
                    print(f"Khởi tạo bài học Video thành công!\nTiêu đề bài học: {current_lesson.lesson_title}")
                elif type_choice == "2":
                    current_lesson = CodingChallenge(code, title)
                    current_lesson._set_duration_minutes(30)
                    print(f"Khởi tạo bài tập Thực Hành Code thành công!\nTiêu đề bài học: {current_lesson.lesson_title}")
                elif type_choice == "3":
                    current_lesson = HybridAssessment(code, title)
                    current_lesson._set_duration_minutes(45)
                    current_lesson.number_of_testcases = 5
                    print(f"Khởi tạo bài kiểm tra Hybrid thành công!\nTiêu đề bài học: {current_lesson.lesson_title}")
                else:
                    print("Lựa chọn loại nội dung không hợp lệ.")
                    continue
                
                lessons.append(current_lesson)
            except Exception as e:
                print(f"Lỗi hệ thống khi khởi tạo: {e}")

        elif choice == "2":
            if not current_lesson:
                print("Hệ thống chưa ghi nhận cấu hình bài học hiện tại. Vui lòng chạy Chức năng 1.")
                continue
                
            print("\n--- THÔNG TIN BÀI HỌC HIỆN TẠI ---")
            print(f"Loại bài học: {current_lesson.__class__.__name__}")
            print(f"Nền tảng: {current_lesson.platform_name}")
            print(f"Mã bài học: {current_lesson.lesson_code}")
            print(f"Tiêu đề bài học: {current_lesson.lesson_title}")
            print(f"Thời lượng bài học: {current_lesson.duration_minutes} phút")
            
            if hasattr(current_lesson, "video_quality"):
                print(f"Chất lượng video: {current_lesson.video_quality}")
            if hasattr(current_lesson, "number_of_testcases"):
                print(f"Số lượng testcase lập trình: {current_lesson.number_of_testcases} bài")
                
            print("\n[Kiểm tra MRO] Chuỗi thứ tự phân cấp kế thừa:")
            for idx, cls in enumerate(current_lesson.__class__.__mro__, 1):
                print(f"  {idx}. {cls}")

        elif choice == "3":
            if not current_lesson:
                print("Chưa chọn bài học hoạt động trên bảng điều khiển.")
                continue
                
            print("\n--- CẬP NHẬT NỘI DUNG & THỜI LƯỢNG ---")
            print("1. Giả lập học viên tăng lượt xem video (Chỉ dành cho Video/Hybrid)")
            print("2. Cập nhật thông số bài học (Thời lượng, testcase...)")
            tx_choice = input("Chọn tác vụ (1-2): ").strip()
            
            try:
                if tx_choice == "1":
                    if hasattr(current_lesson, "play_video"):
                        current_lesson.play_video()
                        print("Ghi nhận thành công! Học viên đã xem video bài học.")
                        print(f"Tổng số lượt xem hiện tại: {current_lesson.view_count} lượt.")
                    else:
                        print("Tác vụ thất bại: Phân hệ bài học này không hỗ trợ tính năng xem video lý thuyết.")
                elif tx_choice == "2":
                    min_input = int(input("Nhập thời lượng phút mới cần cập nhật (Hoặc ấn 0 để bỏ qua giữ nguyên): "))
                    if min_input > 0:
                        current_lesson._set_duration_minutes(min_input)
                    
                    if isinstance(current_lesson, (CodingChallenge, HybridAssessment)):
                        tc_input = input("Nhập số lượng testcase kiểm thử mới bổ sung: ")
                        current_lesson.update_content(tc_input)
                        print("Cập nhật thông số thành công!")
                        print(f"Số lượng testcase hiện tại trên hệ thống: {current_lesson.number_of_testcases} testcases.")
                    else:
                        quality_input = input("Nhập chất lượng phân giải video mới (ví dụ: 4K, 1080p): ")
                        current_lesson.update_content(quality_input)
                        print("Cập nhật thông số thành công!")
                else:
                    print("Tác vụ lựa chọn không hợp lệ.")
            except Exception as e:
                print(f"Cập nhật thất bại (Bẫy số 2): {e}")

        elif choice == "4":
            if not current_lesson:
                print("Yêu cầu cấu hình chọn bài học hoạt động trước.")
                continue
                
            print("\n--- CHI TIẾT ĐIỂM THƯỞNG HOÀN THÀNH ---")
            print(f"Bài học: {current_lesson.lesson_title} (Loại: {current_lesson.__class__.__name__})")
            print(f"Điểm cơ sở hệ thống: {current_lesson.base_completion_points} XP")
            print(f"Thời lượng tích lũy: {current_lesson.duration_minutes} phút")
            
            if hasattr(current_lesson, "number_of_testcases"):
                print(f"Số lượng testcase cấu hình: {current_lesson.number_of_testcases} bài")
            total_xp = current_lesson.calculate_completion_score()
            print(f"Tổng điểm kinh nghiệm (XP) nhận được khi hoàn thành: {total_xp:.0f} XP")

        elif choice == "5":
            if not current_lesson:
                print("Chưa chọn bài học hoạt động hiện tại.")
                continue
                
            print("\n--- ĐỒNG BỘ & SO SÁNH THỜI LƯỢNG (OPERATOR OVERLOADING) ---")
            print(f"Bài học hiện tại (A): {current_lesson.lesson_title} (Thời lượng: {current_lesson.duration_minutes} phút)")
            
            other_lessons = [les for les in lessons if les != current_lesson]
            if not other_lessons:
                print("Hệ thống không tìm thấy bài học đối ứng nào khác để so sánh.")
                continue
                
            print("Danh sách bài học sẵn có trong hệ thống:")
            for idx, les in enumerate(other_lessons):
                print(f"  [{idx}] Mã: {les.lesson_code} - {les.lesson_title} (Thời lượng: {les.duration_minutes} phút)")
                
            try:
                target_idx = int(input("Chọn bài học đối ứng (B) từ danh sách (Nhập số chỉ mục): "))
                target_les = other_lessons[target_idx]
                if current_lesson < target_les:
                    comp_str = "NGẮN HƠN"
                else:
                    comp_str = "DÀI HƠN HOẶC BẰNG"
                print(f"[Kết quả So sánh (__lt__)]: Thời lượng bài học A {comp_str} thời lượng bài học B.")
                total_time = current_lesson + target_les
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời lượng học tập của cả 2 bài học là: {total_time} phút.")
                print("\n[Kiểm tra Bẫy 3 — Thực hiện phép tính sai kiểu dữ liệu]:")
                bad_test = current_lesson + "Chuỗi text ngẫu nhiên"
                if bad_test == NotImplemented:
                    print("-> Thành công: Hệ thống tự động chặn và trả về NotImplemented khi cộng với String.")
            except Exception as e:
                print(f"Lỗi xử lý gộp thời lượng: {e}")

        elif choice == "6":
            if not current_lesson:
                print("Vui lòng chọn hoặc tạo bài học trước khi tiến hành đồng bộ lên đám mây.")
                continue
                
            print("\n--- ĐỒNG BỘ BÀI GIẢNG LÊN NỀN TẢNG ĐÁM MÂY ---")
            print("1. Đồng bộ lên máy chủ AWS S3 Storage")
            print("2. Đồng bộ lên máy chủ Google Cloud Storage")
            print("3. Thử nghiệm Cổng lỗi kết nối kỹ thuật (Kiểm tra Bẫy số 4)")
            gateway_choice = input("Chọn dịch vụ lưu trữ (1-3): ").strip()
            
            try:
                if gateway_choice == "1":
                    service = AWSS3StorageService()
                    sync_to_cloud(service, current_lesson)
                elif gateway_choice == "2":
                    service = GoogleCloudStorageService()
                    sync_to_cloud(service, current_lesson)
                elif gateway_choice == "3":
                    class InvalidCloudService:
                        pass

                    service = InvalidCloudService()
                    sync_to_cloud(service, current_lesson)
                else:
                    print("Lựa chọn nhà cung cấp ngoài danh mục.")
                    continue
            except AttributeError as ae:
                print(f"[Bẫy 4 Bắt được]: {ae}")
            except Exception as e:
                print(f"Đồng bộ lỗi: {e}")

        elif choice == "7":
            print("\nCảm ơn bạn đã trải nghiệm hệ thống Quản lý Bài học Rikkei Academy LMS Pro!")
            break
        else:
            print("Vui lòng nhập chính xác số chỉ mục từ 1 đến 7.")


# Minh họa chạy kiểm thử bảo vệ Lớp trừu tượng (Bẫy số 1)
print("[Kiểm tra Bẫy 1 — Khởi tạo lớp trừu tượng trực tiếp]:")
try:
    instance_error = BaseLesson("LMS1234567", "TEST BASE LESSON")
except TypeError as te:
    print(f"-> Hệ thống bảo vệ nghiêm ngặt thành công: {te}")

if __name__ == "__main__":
    main()
