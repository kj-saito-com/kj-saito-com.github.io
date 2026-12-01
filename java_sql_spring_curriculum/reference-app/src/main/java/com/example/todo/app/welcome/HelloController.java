package com.example.todo.app.welcome;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

/**
 * トップページ（/）にアクセスされたら、ToDo一覧へ移動する。
 * ブランクプロジェクトにあったクラスを書き換えたもの。
 */
@Controller
public class HelloController {

    @GetMapping("/")
    public String home() {
        return "redirect:/todo/list";
    }
}
