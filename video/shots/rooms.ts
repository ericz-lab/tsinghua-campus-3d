/** Inside ten buildings: nobody in the picture, one slow move each, 6 s (5.75 used).  Camera in the room's own metres (web/public/c/in_<id>.json): x right, y inwards from the door, z up. */
import { SHOTS, fly } from "./cap.ts";
type P = [number, number, number];
const slow = (id: string, room: string, hour: number, fov: number, a: [P, P], b: [P, P], mid?: [P, P]) => { SHOTS[id] = { len: 6, room, hour, near: 0.1, cam: fly([[0, a[0], a[1]], ...(mid ? [[3, mid[0], mid[1]] as [number, P, P]] : []), [6, b[0], b[1]]], 0, fov) }; };
// up the marble stairs of the old library
slow("in_libhall", "lib_old_hall", 14, 52, [[0, 0.8, 1.7], [0, 6.5, 3.5]], [[0, 3.6, 3.1], [0, 9.5, 4.7]]);
// down the middle of the reading room, over the green lamps
slow("in_reading", "lib_old_reading", 14, 36, [[0, 1.6, 2.2], [0, 31, 0.5]], [[0, 9, 1.75], [0, 38, 0.9]]);
// sinking through the hall of 逸夫馆
slow("in_yifu", "lib_yifu_hall", 14, 46, [[0, 17.6, 12.6], [0, 40, 9.2]], [[0, 19.6, 8.2], [0, 40, 6.2]]);
// the wooden rings of the humanities library
slow("in_atrium", "lib_hs_atrium", 14, 60, [[12.5, -4.7, 1.9], [27.3, 8.2, 7.4]], [[14.4, -3.2, 3.9], [27.3, 8.2, 8.6]]);
slow("in_sijiao", "sijiao_hall", 14.5, 46, [[2.6, 14, 5.6], [1.2, 4, 5.9]], [[0.6, 13.4, 6.1], [1.7, 4, 6.0]]);
// along the running track above the old gymnasium
slow("in_gym", "xiti_front", 15, 42, [[-8.2, 1.35, 5.5], [8, 10.5, 4.7]], [[-3.2, 1.3, 5.5], [12, 10, 4.9]]);
slow("in_canteen", "tingtao_south", 12, 42, [[-9.2, 8.45, 1.6], [6, 7.4, 2.5]], [[-3, 8.45, 2.0], [12, 7.9, 2.6]]);
slow("in_museum", "tam_lobby", 16.5, 46, [[0, 1.8, 1.4], [0, 24, 5.4]], [[0, 7.4, 2.6], [0, 30, 7.2]]);
slow("in_theatre", "xqhxt_hall", 19, 56, [[0, 36.5, -1.1], [0, 15.5, 10.6]], [[0, 31.5, 1.6], [0, 10, 7.2]]);
// from the stage of 大礼堂 back to the hall and its blue board; the next picture is the same house from outside
slow("in_hall", "auditorium", 19.75, 50, [[0, 31.5, 0.9], [0, 7.3, 5.4]], [[0, 25.8, 3], [0, 7.3, 6.4]]);
