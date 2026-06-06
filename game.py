import pygame   # Thư viện chính để lập trình game
import sys      # Thư viện hệ thống để thoát game (sys.exit)
import random   # Thư viện để sinh ngẫu nhiên độ cao các ống nước

# Khởi tạo pygame
pygame.init()          # Khởi chạy tất cả module của Pygame
pygame.mixer.init()    # Khởi chạy riêng module mixer để xử lý âm thanh/nhạc

# --- CẤU HÌNH CỬA SỔ GAME ---
SCREEN_WIDTH = 400   # Chiều rộng màn hình game (400 pixels)
SCREEN_HEIGHT = 600  # Chiều cao màn hình game (600 pixels)
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT)) # Tạo cửa sổ game
pygame.display.set_caption("Flappy Bird") # Đặt tiêu đề cho cửa sổ game
clock = pygame.time.Clock()               # Tạo bộ đếm thời gian để khống chế FPS (tốc độ khung hình)

# --- KHỞI TẠO TÀI NGUYÊN (ASSETS) ---
try:
    # Tải và co dãn ảnh nền khớp kích thước màn hình
    BACKGROUND = pygame.image.load("data/background.jpg").convert()
    BACKGROUND = pygame.transform.scale(BACKGROUND, (SCREEN_WIDTH, SCREEN_HEIGHT))
    
    # Tải ảnh chú chim và co dãn về kích thước nhỏ gọn (50x35)
    BIRD_IMG = pygame.image.load("data/bird.png").convert_alpha()
    BIRD_IMG = pygame.transform.scale(BIRD_IMG, (50, 35))
    
    # Tải ảnh cột ống nước và co dãn về kích thước (70x500)
    COLUMN_IMG = pygame.image.load("data/colunm.png").convert_alpha()
    COLUMN_IMG = pygame.transform.scale(COLUMN_IMG, (70, 500))
    
    # --- TẢI TIẾNG CLICK KHI NHẢY ---
    # Tự động quét để tìm và tải một trong các định dạng: .mp3, .ogg hoặc .wav
    CLICK_SOUND = None
    for sound_file in ["data/wet-click.mp3", "data/wet-click.ogg", "data/wet-click.wav"]:
        try:
            CLICK_SOUND = pygame.mixer.Sound(sound_file)
            break
        except Exception:
            continue
    if CLICK_SOUND is None:
        raise FileNotFoundError("Không tìm thấy tệp âm thanh nhảy nhảy hợp lệ")

    # --- TẢI TIẾNG VA CHẠM KHI THUA ---
    HIT_SOUND = None
    for sound_file in ["data/hit-sound.mp3", "data/hit-sound.ogg", "data/hit-sound.wav"]:
        try:
            HIT_SOUND = pygame.mixer.Sound(sound_file)
            break
        except Exception:
            continue

    # --- TẢI VÀ PHÁT NHẠC NỀN ---
    for music_file in ["data/background-music.mp3", "data/background-music.ogg", "data/background-music.wav"]:
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(0.3)  # Đặt âm lượng nhạc nền ở mức 30% (vừa nghe)
            pygame.mixer.music.play(-1)         # Phát lặp lại vô tận (-1)
            break
        except Exception:
            continue
except Exception as e:
    # Nếu có lỗi (thiếu file, lỗi định dạng), in ra thông báo và thoát game
    print(f"Lỗi tải tài nguyên: {e}")
    pygame.quit()
    sys.exit()

# Font chữ hiển thị tiếng Việt (ưu tiên các font hỗ trợ Unicode có sẵn trên Windows)
FONT_LARGE = pygame.font.SysFont(["tahoma", "segoe ui", "arial"], 40, bold=True)  # Chữ lớn (Tiêu đề, Điểm)
FONT_MEDIUM = pygame.font.SysFont(["tahoma", "segoe ui", "arial"], 28, bold=True) # Chữ vừa (Nút bấm)
FONT_SMALL = pygame.font.SysFont(["tahoma", "segoe ui", "arial"], 20, bold=True)  # Chữ nhỏ (Hướng dẫn)

# --- CÁC HÀM XỬ LÝ GAME ---

# Hàm sinh ngẫu nhiên cặp ống nước mới
def create_pipe(gap_height=150):
    # Chọn ngẫu nhiên vị trí khe hở theo chiều dọc y (từ 150 đến 400)
    gap_y = random.randint(150, 400)
    
    # Tạo hình chữ nhật va chạm cho ống dưới
    pipe_bottom = COLUMN_IMG.get_rect(midtop=(SCREEN_WIDTH + 50, gap_y + gap_height / 2))
    # Tạo hình chữ nhật va chạm cho ống trên
    pipe_top = COLUMN_IMG.get_rect(midbottom=(SCREEN_WIDTH + 50, gap_y - gap_height / 2))
    return pipe_bottom, pipe_top

# Từ điển toàn cục để lưu vị trí X chính xác dưới dạng số thực (float) phục vụ cho di chuyển mượt mà
pipe_x = {}

# Hàm di chuyển các ống nước sang bên trái
def move_pipes(pipes, speed):
    global pipe_x
    for pipe in pipes:
        pid = id(pipe) # Lấy ID duy nhất của hình chữ nhật ống đó
        if pid not in pipe_x:
            pipe_x[pid] = float(pipe.centerx)
        pipe_x[pid] -= speed            # Trừ vị trí X đi một lượng bằng tốc độ (speed)
        pipe.centerx = int(pipe_x[pid])  # Chuyển đổi về số nguyên để Pygame vẽ tọa độ pixel
    
    # Dọn dẹp từ điển khi ống chạy ra khỏi màn hình bên trái (pipe.right <= 0)
    active_ids = {id(pipe) for pipe in pipes if pipe.right > 0}
    for pid in list(pipe_x.keys()):
        if pid not in active_ids:
            del pipe_x[pid]
            
    return [pipe for pipe in pipes if pipe.right > 0] # Trả về danh sách các ống vẫn nằm trong màn hình

# Hàm vẽ các cột nước lên màn hình
def draw_pipes(pipes):
    for pipe in pipes:
        if pipe.bottom > SCREEN_HEIGHT:
            # Nếu là ống dưới, vẽ ảnh ống nước bình thường
            screen.blit(COLUMN_IMG, pipe)
        else:
            # Nếu là ống trên, lật ngược ảnh ống nước theo chiều dọc
            flip_pipe = pygame.transform.flip(COLUMN_IMG, False, True)
            screen.blit(flip_pipe, pipe)

# Hàm kiểm tra va chạm
def check_collision(pipes, bird_rect):
    for pipe in pipes:
        if bird_rect.colliderect(pipe): # Nếu chim chạm vào bất kỳ ống nào
            return False                # Trả về False (Có va chạm)
    # Nếu chim chạm trần hoặc rơi xuống chạm đất
    if bird_rect.top <= 0 or bird_rect.bottom >= SCREEN_HEIGHT:
        return False
    return True # Trả về True (An toàn)

# Hàm vẽ điểm số
def draw_score(score):
    score_surface = FONT_LARGE.render(str(score), True, (255, 255, 255)) # Tạo chữ màu trắng
    score_rect = score_surface.get_rect(center=(SCREEN_WIDTH / 2, 50))  # Căn giữa màn hình phía trên
    screen.blit(score_surface, score_rect)                              # Vẽ lên màn hình

# --- VÒNG LẶP CHÍNH ---
def main():
    bird_rect = BIRD_IMG.get_rect(center=(100, SCREEN_HEIGHT / 2)) # Đặt chim ở giữa màn hình
    gravity = 0.25         # Gia tốc trọng lực rơi tự do
    bird_movement = 0      # Tốc độ rơi của chim ban đầu bằng 0
    
    pipe_list = []         # Danh sách chứa các ống đang có trên màn hình
    SPAWNPIPE = pygame.USEREVENT # Tạo sự kiện định kỳ để tự động sinh ống mới
    pygame.time.set_timer(SPAWNPIPE, 1400) # Cứ sau 1400 mili-giây (1.4 giây) sinh ra một cặp ống mới
    
    score = 0              # Điểm số ban đầu
    pipe_passed = []       # Danh sách chứa các ống chim đã bay qua thành công
    game_active = True     # Trạng thái game đang hoạt động
    last_speed = 3.0       # Tốc độ trước đó để kiểm tra thay đổi bộ đếm thời gian
    
    # Các cờ trạng thái xử lý lúc va chạm
    continue_screen = False  # Trạng thái đang đếm ngược 5 giây để tiếp tục chơi
    game_over_screen = False # Trạng thái kết thúc game hoàn toàn
    collision_time = 0       # Thời gian lưu mốc thời điểm va chạm xảy ra
    
    # Tạo hình chữ nhật cho nút "TIẾP TỤC" (kích thước 220x50, căn giữa)
    continue_button_rect = pygame.Rect(0, 0, 220, 50)
    continue_button_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80)

    while True:
        # --- CƠ CHẾ TĂNG TỐC ĐỘ VÀ ĐỘ KHÓ ---
        if score >= 45:
            # Điểm từ 45 trở đi: Tăng tốc cuộn thêm 0.1 cho mỗi điểm
            current_speed = 3.0 + (score - 45) * 0.1
            current_speed = min(current_speed, 6.0) # Tốc độ tối đa là 6.0
            
            # Điểm từ 45 trở đi: Thu hẹp khoảng cách khe hở đi 1px mỗi điểm
            current_gap_height = 150.0 - (score - 45) * 1.0
            current_gap_height = max(current_gap_height, 105.0) # Khe hở hẹp nhất là 105px
        else:
            current_speed = 3.0
            current_gap_height = 150.0

        # Nếu tốc độ cuộn tăng lên, đổi thời gian sinh ống để khoảng cách ống không bị giãn ra
        if current_speed != last_speed:
            new_interval = int(4200 / current_speed)
            pygame.time.set_timer(SPAWNPIPE, new_interval)
            last_speed = current_speed

        # --- XỬ LÝ THỜI GIAN ĐẾM NGƯỢC TIẾP TỤC ---
        remaining_time = 0
        if continue_screen:
            elapsed = (pygame.time.get_ticks() - collision_time) / 1000.0 # Tính số giây trôi qua
            remaining_time = 5.0 - elapsed                                # Số giây còn lại
            if remaining_time <= 0: # Hết 5 giây mà không nhấn tiếp tục
                continue_screen = False
                game_over_screen = True # Chuyển sang màn hình Game Over thực sự

        # --- BẮT CÁC SỰ KIỆN TỪ NGƯỜI DÙNG (Bàn phím, Chuột) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT: # Bấm nút [X] tắt cửa sổ game
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE: # Nhấn phím SPACE
                    if game_active:
                        # Nếu đang chơi: Chim nhảy bay lên
                        bird_movement = 0
                        bird_movement -= 5
                        CLICK_SOUND.play() # Phát tiếng nhảy
                    elif continue_screen:
                        # Nếu đang ở màn đếm ngược: Tiếp tục chơi từ điểm hiện tại
                        game_active = True
                        continue_screen = False
                        pipe_list.clear() # Xóa các ống cũ để tránh chết ngay lập tức
                        bird_rect.center = (100, SCREEN_HEIGHT / 2) # Đưa chim về giữa
                        bird_movement = 0
                        pygame.mixer.music.play(-1) # Phát lại nhạc nền
                    elif game_over_screen:
                        # Nếu ở màn Game Over: Reset lại game hoàn toàn (điểm về 0)
                        game_active = True
                        game_over_screen = False
                        pipe_list.clear()
                        pipe_passed.clear()
                        bird_rect.center = (100, SCREEN_HEIGHT / 2)
                        bird_movement = 0
                        score = 0
                        last_speed = 3.0
                        pygame.time.set_timer(SPAWNPIPE, 1400)
                        pygame.mixer.music.play(-1)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: # Nhấp chuột trái
                if continue_screen:
                    # Kiểm tra xem có nhấp trúng nút "TIẾP TỤC" không
                    if continue_button_rect.collidepoint(event.pos):
                        game_active = True
                        continue_screen = False
                        pipe_list.clear()
                        bird_rect.center = (100, SCREEN_HEIGHT / 2)
                        bird_movement = 0
                        pygame.mixer.music.play(-1)
                        
            # Sự kiện định kỳ sinh ống nước mới
            if event.type == SPAWNPIPE and game_active:
                pipe_list.extend(create_pipe(current_gap_height))

        # --- CẬP NHẬT TRẠNG THÁI GAME KHI ĐANG CHƠI ---
        if game_active:
            # 1. Trọng lực kéo chim rơi xuống
            bird_movement += gravity
            bird_rect.centery += int(bird_movement)
            # 2. Di chuyển các ống nước sang bên trái
            pipe_list = move_pipes(pipe_list, current_speed)
            
            # 3. Kiểm tra va chạm
            if not check_collision(pipe_list, bird_rect):
                # Nếu va chạm xảy ra
                game_active = False
                continue_screen = True # Chuyển sang màn đếm ngược
                collision_time = pygame.time.get_ticks() # Lưu thời gian bắt đầu va chạm
                if HIT_SOUND:
                    HIT_SOUND.play() # Phát tiếng va chạm
                pygame.mixer.music.stop() # Tạm thời dừng nhạc nền
            else:
                # 4. Tính điểm nếu chú chim vượt qua cột
                for pipe in pipe_list:
                    if pipe.centerx < bird_rect.centerx and pipe not in pipe_passed:
                        pipe_passed.append(pipe)
                        score += 0.5 # Cộng 0.5 điểm cho mỗi ống nước qua (ống trên + ống dưới = 1.0 điểm)

        # --- VẼ ĐỒ HỌA TRÊN MÀN HÌNH ---
        # 1. Luôn vẽ nền trời đầu tiên
        screen.blit(BACKGROUND, (0, 0))
        
        if game_active:
            # Vẽ các ống, chim và điểm khi đang chơi bình thường
            draw_pipes(pipe_list)
            screen.blit(BIRD_IMG, bird_rect)
            draw_score(int(score))
            
        elif continue_screen:
            # Màn hình chờ 5 giây:
            draw_pipes(pipe_list) # Vẫn vẽ ống (bị đóng băng vị trí)
            screen.blit(BIRD_IMG, bird_rect) # Vẽ chim
            
            # Vẽ một lớp phủ màu đen bán trong suốt (alpha = 160) tạo hiệu ứng kính mờ tối
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            
            # Vẽ chữ "BẠN ĐÃ VA CHẠM!" màu cam
            title_text = FONT_LARGE.render("BẠN ĐÃ VA CHẠM!", True, (255, 69, 0))
            title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
            screen.blit(title_text, title_rect)
            
            # Vẽ số giây đếm ngược màu trắng
            countdown_val = int(remaining_time + 1)
            countdown_text = FONT_LARGE.render(str(countdown_val), True, (255, 255, 255))
            countdown_rect = countdown_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
            screen.blit(countdown_text, countdown_rect)
            
            # Vẽ nút bấm hình chữ nhật bo tròn màu xanh lục
            pygame.draw.rect(screen, (0, 200, 100), continue_button_rect, border_radius=12)
            pygame.draw.rect(screen, (255, 255, 255), continue_button_rect, width=2, border_radius=12) # Viền trắng
            
            # Vẽ chữ "TIẾP TỤC" căn giữa nút
            btn_text = FONT_MEDIUM.render("TIẾP TỤC", True, (255, 255, 255))
            btn_text_rect = btn_text.get_rect(center=continue_button_rect.center)
            screen.blit(btn_text, btn_text_rect)
            
            # Vẽ hướng dẫn nhỏ bên dưới
            info_text = FONT_SMALL.render("Nhấn SPACE hoặc Nhấp chuột", True, (200, 200, 200))
            info_rect = info_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150))
            screen.blit(info_text, info_rect)
            
            # Hiển thị điểm số hiện tại
            draw_score(int(score))
            
        elif game_over_screen:
            # Màn hình Game Over thật sự (điểm về 0):
            game_over_surface = FONT_LARGE.render("GAME OVER", True, (200, 0, 0)) # Chữ đỏ
            game_over_rect = game_over_surface.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 50))
            
            retry_surface = FONT_MEDIUM.render("Press SPACE to Restart", True, (255, 255, 255)) # Chữ trắng
            retry_rect = retry_surface.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + 20))
            
            screen.blit(game_over_surface, game_over_rect)
            screen.blit(retry_surface, retry_rect)
            draw_score(int(score))

        # Cập nhật các thay đổi đồ họa vẽ được lên cửa sổ
        pygame.display.update()
        # Khống chế tốc độ vòng lặp game chạy đúng 60 khung hình / giây (60 FPS)
        clock.tick(60)

# Khởi chạy hàm chính nếu chạy trực tiếp tệp này
if __name__ == "__main__":
    main()