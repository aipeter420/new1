def side(p, l):
    x1, y1, x2, y2 = l
    return (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)

def crossing(prev, cur, line):
    """+1 / -1 ถ้าจุดเคลื่อนที่ prev->cur ตัดผ่าน 'ช่วงเส้น' จริงๆ (ไม่ใช่เส้นสมมุติที่ยืดออกไป), 0 ถ้าไม่ตัด"""
    d1, d2 = side(prev, line), side(cur, line)
    if d1 * d2 >= 0:
        return 0
    a, b = (line[0], line[1]), (line[2], line[3])
    mv = (prev[0], prev[1], cur[0], cur[1])
    e1, e2 = side(a, mv), side(b, mv)
    if e1 * e2 >= 0:
        return 0
    return 1 if d2 > 0 else -1
