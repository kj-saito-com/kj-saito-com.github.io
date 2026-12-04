"""Day8（最終課題）の図を作る。出力先: assets/figures/day8/"""
from parts import W, points
from svgkit import Svg


def summary():
    s = Svg(W, 206, '教材全体のまとめ：仕事の話を受け取ったら',
            '1、相手が実現したいことは何か。または、何が起きているか。'
            '2、どこまで分かっていて、何が分かっていないか。3、次に誰が何をするか。')
    points(s, [('1  相手が実現したいことは何か', 'または、何が起きているか'),
               ('2  どこまで分かっているか', '何が分かっていないかも、分けて示す'),
               ('3  次に誰が何をするか', '決める人と、次に連絡する時刻まで')])
    return s


FIGURES = {'summary': summary}
