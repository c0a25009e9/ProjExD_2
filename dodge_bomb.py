import os
import sys
import pygame as pg
import random
import time

WIDTH, HEIGHT = 1100, 650
DELTA={
    pg.K_UP:(0,-5),pg.K_DOWN:(0,+5),pg.K_LEFT:(-5,0),pg.K_RIGHT:(+5,0)
       }
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct: pg.Rect) -> tuple[bool,bool]:
    """
    引数：こうかとんRectかばくだんRect(Surfaceじゃないよ)
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko,tate=True,True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    """
    引数：screenサーフェス
    戻り値：なし
    黒い矩形と文字と画像を合わせたゲームオーバー画面
    """
    # 画面
    blbg_img = pg.Surface((WIDTH, HEIGHT))  # 四角用のサーフェス
    #黒の背景
    pg.draw.rect(blbg_img,(0,0,0),pg.Rect(0,0,WIDTH,HEIGHT),)  # 黒い四角
    blbg_img.set_alpha(220)  # 透明度
    # 文字
    fonto = pg.font.Font(None,80)
    txt = fonto.render("Game Over",True, (255,255,255))
    blbg_img.blit(txt,[415,HEIGHT/2])
    # こうかとんの画像
    kk2_img=pg.image.load("fig/8.png")
    blbg_img.blit(kk2_img,[WIDTH/3,HEIGHT/2])
    blbg_img.blit(kk2_img,[WIDTH*2/3,HEIGHT/2])
    # 画面surfaceをscreenにblit
    screen.blit(blbg_img,[0,0])
    pg.display.update()
    time.sleep(5)  # 5秒間表示


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：爆弾Surfaceのリストと加速度のリストのタプル
    10段階大きさと速度が変化するような値のリストの作成
    """
    bb_imgs=[]  # 大きさの空リスト
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)  # 10回追加
    bb_accs = [a for a in range(1,11)]  # 加速度を10回変化させる値を追加
    return bb_imgs,bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数：なし
    戻り値：rotozoomしたSurfaceを値とした辞書
    移動量タプルと対応する画像Surfaceの辞書を返す
    """
    ori_kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9) #左向き、普通の状態
    ch_kk_img = pg.transform.flip(pg.image.load("fig/3.png"), True, False) #右向き、反転状態
    kk_dict = {
        ( 0, 0): pg.transform.rotozoom(ori_kk_img,0,1.0),  # キー押下がない場合
        (+5, 0): pg.transform.rotozoom(ch_kk_img,0,1.0),  # 右
        (+5,-5): pg.transform.rotozoom(ch_kk_img,45,1.0),  # 右上
        ( 0,-5): pg.transform.rotozoom(ch_kk_img,90,1.0),  # 上
        (-5,-5): pg.transform.rotozoom(ori_kk_img,315,1.0),  # 左上
        (-5, 0): pg.transform.rotozoom(ori_kk_img,0,1.0),  # 左
        (-5,+5): pg.transform.rotozoom(ori_kk_img,45,1.0),  # 左下
        ( 0,+5): pg.transform.rotozoom(ch_kk_img,270,1.0),  # 下
        (+5,+5): pg.transform.rotozoom(ch_kk_img,315,1.0),  # 右下
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img,(255,0,0),(10,10),10)
    bb_img.set_colorkey((0, 0, 0))
    bb_rct = bb_img.get_rect()  # 爆弾RECTの状態
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0

    bb_imgs,bb_accs = init_bb_imgs()

    kk_imgs=get_kk_imgs()  # 移動量タプルと対応する画像Surfaceの辞書
    
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
            
        # 爆弾に衝突したら、ゲームオーバーの画面を呼び出す
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return  # ゲームオーバー
        
        screen.blit(bg_img, [0, 0]) 

        avx = vx*bb_accs[min(tmr//500, 9)]  # xの値
        avy = vy*bb_accs[min(tmr//500, 9)]  # yの値
        bb_img=bb_imgs[min(tmr//500, 9)]  # 大きさ

        if bb_img !=pg.Surface((20,20)):  # 大きさが初めの状態じゃないなら変化
            bb_rct.width = bb_img.get_rect().width
        
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_rct.move_ip(sum_mv)

        kk_img = kk_imgs[tuple(sum_mv)]  # 辞書のキーでrotozoomを取り出す

        if check_bound(kk_rct) != (True,True):
            kk_rct.move_ip(-sum_mv[0],-sum_mv[1])
        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(avx,avy)
        yoko,tate=check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *=-1
        screen.blit(bb_img,bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)



if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
