import cv2
import face_recognition
import numpy as np

# المتغيرات العالمية لحفظ نتائج التعرف على الوجه
current_face_locations = []
current_face_names = []

# ----------------------------
# 1. تهيئة الكاميرا
# ----------------------------
def setup_camera():
    """
    تهيئة الكاميرا وإرجاع كائن الكاميرا.
    """
    camera = cv2.VideoCapture(0)  # 0 يعني استخدام الكاميرا الافتراضية
    if not camera.isOpened():
        print("Error: Could not open video stream.")
        exit()
    print("Camera opened successfully.")
    return camera

# ----------------------------
# 2. تحميل صور الأشخاص المعروفين
# ----------------------------
def load_known_faces():
    """
    تحميل صور الأشخاص المعروفين وتحويلها إلى تمثيلات رقمية (encodings) للتعرف عليهم.
    """
    known_encodings = []
    known_names = []

    # مثال: تحميل صورة يامال
    yamal_image = face_recognition.load_image_file("faces/yamal.JPEG")
    yamal_encoding = face_recognition.face_encodings(yamal_image)[0]
    known_encodings.append(yamal_encoding)
    known_names.append("yamal")

    # مثال: تحميل صورة ترامب
    trumb_image = face_recognition.load_image_file("faces/trump.JPG")
    trumb_encoding = face_recognition.face_encodings(trumb_image)[0]
    known_encodings.append(trumb_encoding)
    known_names.append("trumb")

    # مثال: تحميل صورة عمي وعم عيالي
    messi_image = face_recognition.load_image_file("faces/messi1.jpg")
    messi_encoding = face_recognition.face_encodings(messi_image)[0]
    known_encodings.append(messi_encoding)
    known_names.append("messi")

    print("Known faces loaded successfully.")
    return known_encodings, known_names

# ----------------------------
# 3. كشف الوجوه في الإطار الحالي
# ----------------------------
def detect_faces_in_frame(frame):
    """
    كشف مواقع الوجوه في الإطار وتقليل حجم الصورة لتسريع المعالجة.
    """
    # تصغير الإطار لتسريع المعالجة
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    # تحويل الصورة من BGR إلى RGB
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    # كشف مواقع الوجوه
    face_locations = face_recognition.face_locations(rgb_small_frame)
    return face_locations, rgb_small_frame

# ----------------------------
# 4. التعرف على الوجوه
# ----------------------------
def recognize_faces(rgb_frame, face_locations, known_encodings, known_names):
    """
    مقارنة وجوه الإطار الحالي مع الوجوه المعروفة.
    """
    face_names = []
    if len(face_locations) == 0:
        return []

    # الحصول على التمثيلات الرقمية للوجوه المكتشفة
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    for face_encoding in face_encodings:
        # مقارنة الوجه الحالي بالوجوه المعروفة
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
        name = "Unknown"
        confidence = "N/A"

        # حساب المسافة بين الوجه المكتشف والوجوه المعروفة
        face_distances = face_recognition.face_distance(known_encodings, face_encoding)
        best_match_index = np.argmin(face_distances)

        if matches[best_match_index]:
            name = known_names[best_match_index]
            confidence = f"{100 * (1 - face_distances[best_match_index]):.2f}%"

        face_names.append(f"{name} ({confidence})")

    return face_names

# ----------------------------
# 5. رسم النتائج على الإطار
# ----------------------------
def draw_results(frame, face_locations, face_names):
    """
    رسم مستطيلات حول الوجوه وعرض الأسماء ومستوى الثقة.
    """
    for (top, right, bottom, left), name in zip(face_locations, face_names):
        # إعادة تكبير مواقع الوجه لأنها كانت مصغرة
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        # اختيار اللون: أخضر للمعروف، أحمر لغير معروف
        color = (0, 255, 0) if "Unknown" not in name else (0, 0, 255)

        # رسم المستطيل حول الوجه
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

        # رسم مستطيل صغير لوضع الاسم داخله
        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
        font = cv2.FONT_HERSHEY_DUPLEX
        cv2.putText(frame, name, (left + 6, bottom - 6), font, 0.7, (255, 255, 255), 1)

    return frame

# ----------------------------
# 6. البرنامج الرئيسي
# ----------------------------
def main():
    print("Starting Face Recognition Application...")
    camera = setup_camera()
    known_encodings, known_names = load_known_faces()

    process_this_frame = True
    global current_face_locations
    global current_face_names

    while True:
        ret, frame = camera.read()
        if not ret:
            print("Error: Failed to grab frame.")
            break

        # معالجة كل إطارين لتسريع الأداء
        if process_this_frame:
            current_face_locations, rgb_frame = detect_faces_in_frame(frame)
            current_face_names = recognize_faces(rgb_frame, current_face_locations, known_encodings, known_names)
        process_this_frame = not process_this_frame

        # رسم النتائج على الإطار
        frame = draw_results(frame, current_face_locations, current_face_names)

        # عرض الإطار
        cv2.imshow('Video', frame)

        # الضغط على 'q' للخروج
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()
    print("Application terminated.")

# ----------------------------
# تنفيذ البرنامج
# ----------------------------
if __name__ == "__main__":
    main()
