#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill rcssmonitor_zh_CN.ts with Chinese translations.

Messages are matched by ordinal index (dump order is stable because the .ts
file is not regenerated).  Each entry carries the expected <source> text so a
mismatch aborts instead of silently writing a wrong translation.
"""
import re
import sys
import html
import os
from xml.sax.saxutils import escape

TS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rcssmonitor_zh_CN.ts')

ABOUT_SRC = ("The RoboCup Soccer Simulator Monitor (rcssmonitor) is used to view\n"
             "the simulation as it takes place by connecting to the rcssserver or\n"
             "to view the playback of a simulation by loading a game log file.\n"
             "\n"
             "The RoboCup Soccer Simulator Official Web Page:\n"
             "  http://rcsoccersim.github.io/\n"
             "Author:\n"
             "  The RoboCup Soccer Simulator Maintenance Committee.")

ABOUT_ZH = ("RoboCup 足球仿真监视器（rcssmonitor）用于连接 rcssserver\n"
            "实时观看仿真过程，也可以打开比赛记录文件回放仿真。\n"
            "\n"
            "RoboCup 足球仿真器官方网站：\n"
            "  http://rcsoccersim.github.io/\n"
            "作者：\n"
            "  RoboCup 足球仿真器维护委员会。")

# index: (expected source, chinese)
TR = {
    1: ("Config", "设置"),
    2: ("Show", "显示"),
    3: ("Canvas", "画布"),
    4: ("Color", "颜色"),
    5: ("Font", "字体"),
    6: ("Zoom", "缩放"),
    7: ("+", "+"),
    8: ("Z", "Z"),
    9: ("-", "-"),
    10: ("Fit", "适应"),
    11: ("Scale:", "比例："),
    12: ("0.0", "0.0"),
    13: ("Object Size", "对象大小"),
    14: ("Ball:", "球："),
    15: ("0.35", "0.35"),
    16: (" Player:", " 球员："),
    17: (" Focus Point:", " 焦点："),
    18: ("2.0", "2.0"),
    19: ("Canvas Size", "画布大小"),
    20: (" Width:", " 宽度："),
    21: ("640", "640"),
    22: (" Height:", " 高度："),
    23: ("480", "480"),
    24: ("apply", "应用"),
    25: (" Team Graphic Scale:", " 队伍图标比例："),
    26: ("Player Info", "球员信息"),
    27: ("Unum", "号码"),
    28: ("Type", "类型"),
    29: ("Card", "红黄牌"),
    30: ("Illegal Defense", "非法防守"),
    31: ("Stamina", "体力"),
    32: ("Stamina Capacity", "体力上限"),
    33: ("View Area", "视野范围"),
    34: ("Focus Point", "焦点"),
    35: ("Catch Area", "接球范围"),
    36: ("Tackle Area", "抢断范围"),
    37: ("Kick Accel Area", "踢球加速范围"),
    38: ("Pointto", "指向"),
    39: ("Ball Info", "球信息"),
    40: ("Velocity Cycles:", "速度显示周期："),
    41: ("Score Board", "比分板"),
    42: ("Team Graphic", "队伍图标"),
    43: ("Keepaway Area", "控球范围"),
    44: ("Flag", "标志旗"),
    45: ("Ball", "球"),
    46: ("Player", "球员"),
    47: ("Offside Line", "越位线"),
    48: ("Draw Info", "绘制信息"),
    49: ("Focus", "焦点"),
    50: ("Selected Player", "选中球员"),
    51: ("Fix", "固定"),
    52: ("Player Selection", "球员选择"),
    53: ("Auto", "自动"),
    54: ("Auto left", "自动（左）"),
    55: ("Auto right", "自动（右）"),
    56: ("Unselect", "取消选择"),
    57: ("No Selection", "未选择"),
    58: ("Right Number: 11", "Right Number: 11"),
    59: ("Misc", "其他"),
    60: ("Anti Aliasing", "抗锯齿"),
    61: ("Grid Lines", "网格线"),
    62: ("Grid Coordinates", "网格坐标"),
    63: ("Step:", "步长："),
    64: (" 0.0", " 0.0"),
    65: ("Trace", "轨迹"),
    66: ("0", "0"),
    67: ("All", "全部"),
    68: ("Line/Point", "线/点"),
    69: ("Score Board Background", "比分板背景"),
    70: ("Default", "默认"),
    71: ("Cancel", "取消"),
    72: ("Field", "球场"),
    73: ("Line", "线条"),
    74: ("Score Board Font", "比分板字体"),
    75: ("Ball Velocity", "球速度"),
    76: ("Player Pen", "球员画笔"),
    77: ("Left Team", "左队"),
    78: ("Left Goalie", "左队门将"),
    79: ("Right Team", "右队"),
    80: ("Right Goalie", "右队门将"),
    81: ("Player Number", "球员号码"),
    82: ("Neck", "朝向"),
    83: ("Large View Area", "大视野"),
    84: ("Ball Collision", "球碰撞"),
    85: ("Player Collision", "球员碰撞"),
    86: ("Effort Decayed", "体力消耗"),
    87: ("Recovery Decayed", "体力恢复"),
    88: ("Kick", "踢球"),
    89: ("Kick Fault", "踢球失误"),
    90: ("Kick Acceleration", "踢球加速度"),
    91: ("Catch", "接球"),
    92: ("Catch Fault", "接球失误"),
    93: ("Tackle", "抢断"),
    94: ("Tackle Fault", "抢断失误"),
    95: ("Foul Charged", "犯规累积"),
    96: ("Measure", "测量"),
    97: ("Drop Ball", "坠球"),
    98: ("Free Kick Left", "左队任意球"),
    99: ("Free Kick Right", "右队任意球"),
    100: (" (", " ("),
    101: (",", ","),
    102: (")", ")"),
    103: ("Cycle Slider.", "周期滑块。"),
    104: ("Cycle Slider", "周期滑块"),
    105: (" ", " "),
    106: ("Open Game Log", "打开比赛记录"),
    107: ("Open a game log file.", "打开一个比赛记录文件。"),
    108: ("&Quit", "退出(&Q)"),
    109: ("Exit the application.", "退出程序。"),
    110: ("&Connect", "连接(&C)"),
    111: ("Connect &to ...", "连接到(&T)..."),
    112: ("Connect to the rcssserver on the remote host.",
          "连接远程主机上的 rcssserver。"),
    113: ("&Disconnect", "断开(&D)"),
    114: ("Disonnect from rcssserver.", "断开与 rcssserver 的连接。"),
    115: ("Live Mode", "实时模式"),
    116: ("Set monitor to live mode.(", "将监视器切换到实时模式。（"),
    117: (")", "）"),
    118: ("Play/Stop", "播放/停止"),
    119: ("Play/Stop the log player. (", "播放/停止日志播放器。（"),
    120: ("Step Backward", "后退一帧"),
    121: ("One step backward the log player.(", "日志播放器后退一帧。（"),
    122: ("Step Forward", "前进一帧"),
    123: ("One step forward the log player.(", "日志播放器前进一帧。（"),
    124: ("Decelerate", "减速"),
    125: ("Decelerate the replaying speed.(", "降低回放速度。（"),
    126: ("Accelerate", "加速"),
    127: ("Accelerate the replaying speed.(", "提高回放速度。（"),
    128: ("Previous score", "上一个进球"),
    129: ("Ctrl+G", "Ctrl+G"),
    130: ("Go to the previous goal scene.(", "跳到上一个进球画面。（"),
    131: ("Next score", "下一个进球"),
    132: ("Go to the next goal scene.(", "跳到下一个进球画面。（"),
    133: ("Go First", "跳到开头"),
    134: ("Go Last", "跳到结尾"),
    135: ("&KickOff", "开球(&K)"),
    136: ("Send kick-off command.", "发送开球命令。"),
    137: ("Yellow Card", "黄牌"),
    138: ("Call yellow card.", "出示黄牌。"),
    139: ("Red Card", "红牌"),
    140: ("Call red card.", "出示红牌。"),
    141: ("Menu Bar", "菜单栏"),
    142: ("Show/Hide menu bar.", "显示/隐藏菜单栏。"),
    143: ("Tool Bar", "工具栏"),
    144: ("Show/Hide tool bar.", "显示/隐藏工具栏。"),
    145: ("Status Bar", "状态栏"),
    146: ("Show/Hide status bar.", "显示/隐藏状态栏。"),
    147: ("&Full Screen", "全屏(&F)"),
    148: ("F11", "F11"),
    149: ("Toggle full screen.", "切换全屏。"),
    150: ("Player Type List", "球员类型列表"),
    151: ("Meta+H", "Meta+H"),
    152: ("Ctrl+H", "Ctrl+H"),
    153: ("Show player type list dialog.", "显示球员类型列表对话框。"),
    154: ("Preference", "设置"),
    155: ("Meta+V", "Meta+V"),
    156: ("Ctrl+V", "Ctrl+V"),
    157: ("Show view config dialog.", "打开视图设置对话框。"),
    158: ("&File", "文件(&F)"),
    159: ("&Monitor", "监视器(&M)"),
    160: ("&Referee", "裁判(&R)"),
    161: ("Change Playmode", "更改比赛模式"),
    162: ("&View", "视图(&V)"),
    163: ("Window &Style", "窗口样式(&S)"),
    164: ("&Help", "帮助(&H)"),
    165: ("About", "关于"),
    166: ("Show the about dialog.", "显示关于对话框。"),
    167: ("Shortcut Keys", "快捷键"),
    168: ("Print available shortcut keys.", "打印可用快捷键。"),
    169: ("About Qt", "关于 Qt"),
    170: ("LogPlayer", "日志播放器"),
    171: ("Ready", "就绪"),
    172: ("(0.0, 0.0)", "(0.0, 0.0)"),
    173: ("(-60.0, -30.0)", "(-60.0, -30.0)"),
    174: ("ZoomIn", "放大"),
    175: ("Zoom in.", "放大。"),
    176: ("ZoomOut", "缩小"),
    177: ("Zoom out.", "缩小。"),
    178: ("Fit Field Size", "适应球场大小"),
    179: ("Fit field size to the screen.", "让球场大小适应屏幕。"),
    180: ("Show Player Number", "显示球员号码"),
    181: ("Show/Hide player number.", "显示/隐藏球员号码。"),
    182: ("Show Player Type Id", "显示球员类型 ID"),
    183: ("Show/Hide player type id.", "显示/隐藏球员类型 ID。"),
    184: ("Show Stamina", "显示体力"),
    185: ("Show/Hide player's stamina.", "显示/隐藏球员体力。"),
    186: ("Show View Area", "显示视野范围"),
    187: ("Show/Hide player's view area.", "显示/隐藏球员视野范围。"),
    188: ("Show Catch Area", "显示接球范围"),
    189: ("Show/Hide goalie's catchable area.", "显示/隐藏门将可接球范围。"),
    190: ("Show Tackle Area", "显示抢断范围"),
    191: ("Show/Hide player's tackle area if player can tackle the ball.",
          "显示/隐藏球员可抢断球时的抢断范围。"),
    192: ("Show Kick Accel Area", "显示踢球加速范围"),
    193: ("Show/Hide player's kick accel area if player can kick the ball.",
          "显示/隐藏球员可踢球时的踢球加速范围。"),
    194: ("Show Pointto", "显示指向"),
    195: ("Show/Hide player's pointing position.", "显示/隐藏球员的指向位置。"),
    196: ("Show Score Board", "显示比分板"),
    197: ("Show Ball", "显示球"),
    198: ("Show/Hide ball.", "显示/隐藏球。"),
    199: ("Show Players", "显示球员"),
    200: ("Show/Hide players.", "显示/隐藏球员。"),
    201: ("Show Flags", "显示标志旗"),
    202: ("Show/Hide flags.", "显示/隐藏标志旗。"),
    203: ("Show Offside Line", "显示越位线"),
    204: ("Show/Hide offside lines.", "显示/隐藏越位线。"),
    205: ("Select Left 11", "选择左队 11 号"),
    206: ("Select left player 11", "选择左队 11 号球员"),
    207: ("Select Right 11", "选择右队 11 号"),
    208: ("Select right player 11", "选择右队 11 号球员"),
    209: ("Focus Ball", "跟随球"),
    210: ("Toggle automatic ball focus mode.", "切换自动跟随球模式。"),
    211: ("Focus selected player", "跟随选中球员"),
    212: ("Toggle automatic player focus mode.", "切换自动跟随球员模式。"),
    213: ("Select the ball nearest player automatically",
          "自动选择离球最近的球员"),
    214: ("Toggle automatic player selection from all players.",
          "切换从全部球员中自动选择。"),
    215: ("Select the ball nearest left player automatically",
          "自动选择左队离球最近的球员"),
    216: ("Toggle automatic player selection from left team.",
          "切换从左队中自动选择。"),
    217: ("Select the ball nearest right player automatically",
          "自动选择右队离球最近的球员"),
    218: ("Toggle automatic player selection from right team.",
          "切换从右队中自动选择。"),
    219: ("Unselect player", "取消选择球员"),
    220: ("Unselect the player.", "取消选择该球员。"),
    221: ("Failed to read [", "无法读取["),
    222: ("]", "]"),
    223: ("\nQuit the application...", "\n退出程序……"),
    224: ("Error", "错误"),
    225: ("Empty log file [", "日志文件为空["),
    226: ("...", "……"),
    227: (" - ", " - "),
    228: ("Empty host name.", "主机名为空。"),
    229: ("Connect to %1 ...", "正在连接 %1……"),
    230: ("Connection failed.", "连接失败。"),
    231: ("-", "-"),
    232: ("\n\n", "\n\n"),
    233: (ABOUT_SRC, ABOUT_ZH),
    234: ("About ", "关于 "),
    235: ("key", "按键"),
    236: ("action", "动作"),
    237: ("Game Log files (*.rcg *.rcg.gz);;All files (*)",
          "比赛记录 (*.rcg *.rcg.gz);;所有文件 (*)"),
    238: ("Game Log files (*.rcg);;All files (*)", "比赛记录 (*.rcg);;所有文件 (*)"),
    239: ("Choose a game log file to open", "选择要打开的比赛记录文件"),
    240: ("KickOff", "开球"),
    241: ("Input sserver host name", "输入服务器主机名"),
    242: ("Host name: ", "主机名："),
    243: ("Drop ball at (%1, %2)", "在 (%1, %2) 坠球"),
    244: ("Free kick left at (%1, %2)", "左队任意球 (%1, %2)"),
    245: ("Free kick right at (%1, %2)", "右队任意球 (%1, %2)"),
    246: ("Yellow card (%1 %2)", "黄牌 (%1 %2)"),
    247: ("Red card (%1 %2)", "红牌 (%1 %2)"),
    248: ("Left %1", "左队 %1"),
    249: ("Right %1", "右队 %1"),
    250: ("Select Player", "选择球员"),
    251: ("PlayMode Change", "比赛模式变更"),
    252: ("Server is running without coach mode.", "服务器未启用教练模式。"),
    253: ("Unsupported playmode ", "不支持的模式 "),
    254: ("Canvas Resize", "画布调整"),
    255: ("Too small canvas width: %1. minimum=%2", "画布宽度太小：%1，最小=%2"),
    256: ("Too small canvas height: %1. minimum=%2", "画布高度太小：%1，最小=%2"),
    257: ("Player Type List", "球员类型列表"),
    258: ("id", "编号"),
    259: ("Size", "体型"),
    260: ("Speed Real/Max", "速度 实际/最大"),
    261: ("AccMax", "最大加速度"),
    262: ("DashRate", "冲刺率"),
    263: ("Decay", "衰减"),
    264: ("IMoment", "惯量"),
    265: ("Kickable", "可踢半径"),
    266: ("KickMargin", "踢球余量"),
    267: ("KickRate", "踢球概率"),
    268: ("KickRand", "踢球随机"),
    269: ("UnrelCatch", "不稳接球"),
    270: ("StamInc", "体力增长"),
    271: ("ExtStam", "额外体力"),
    272: ("Eft Max-Min", "效果 最大-最小"),
    273: ("FoulProb", "犯规概率"),
    274: ("-00.000", "-00.000"),
    275: ("parsing a game log file...", "正在解析比赛记录文件……"),
    276: ("Time: 0", "时间：0"),
}


def main():
    text = open(TS, encoding='utf-8').read()
    blocks = list(re.finditer(r'<message>.*?</message>', text, re.S))
    if len(blocks) != len(TR):
        sys.exit('message count %d != table %d' % (len(blocks), len(TR)))

    out = []
    pos = 0
    changed = 0
    same = 0
    for i, m in enumerate(blocks, 1):
        blk = m.group(0)
        sm = re.search(r'<source>(.*?)</source>', blk, re.S)
        if not sm:
            sys.exit('no source in message %d' % i)
        src = html.unescape(sm.group(1))
        exp, zh = TR[i]
        if src != exp:
            sys.exit('message %d source mismatch:\n  got=%r\n  exp=%r' % (i, src, exp))
        if zh == exp:
            same += 1
        else:
            changed += 1
        new = '<translation>%s</translation>' % escape(zh)
        blk2, n = re.subn(r'<translation[^>]*>.*?</translation>', new, blk, flags=re.S)
        if n != 1:
            sys.exit('message %d: %d translation elements' % (i, n))
        out.append(text[pos:m.start()])
        out.append(blk2)
        pos = m.end()
    out.append(text[pos:])

    with open(TS, 'w', encoding='utf-8') as f:
        f.write(''.join(out))
    print('translated=%d identical=%d total=%d' % (changed, same, len(TR)))


if __name__ == '__main__':
    main()
