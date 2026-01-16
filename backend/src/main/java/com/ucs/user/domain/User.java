package com.ucs.user.domain;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.ucs.audio.domain.AudioFavorite;
import com.ucs.audio.domain.AudioLike;
import com.ucs.board.domain.QnaBoard;
import com.ucs.term.domain.UserTerm;
import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "USERS")
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "USER_ID")
    private Long id;

    @Column(name = "USER_NAME", length = 50)
    private String name;

    @Column(name = "USER_PW", length = 200)
    private String password;

    @Column(name = "USER_EMAIL", length = 100)
    private String email;

    @Column(name = "USER_MOBILE_NUM", length = 10)
    private String mobileNum;

    @JsonFormat(shape = JsonFormat.Shape.STRING, pattern = "yyyy-MM-dd")
    @Column(name = "USER_BIRTH")
    private LocalDateTime birth;

    @Enumerated(EnumType.STRING)
    @Column(name = "USER_ROLE", length = 10)
    private Role role;

    @Column(name = "USER_NICK_NAME", length = 50)
    private String nickName;

    // 관계들
    // cascadetype -> 부모의 행위로 인해 제거 ex) 게시판 삭제시 해당 관련된 댓글 데이터 일괄 삭제
    // orphanRemoval -> 부모가 살아있어도 연관관계가 제거 될 경우 orphan(고아)로 판단하여 자체적으로 삭제 ex) 게시판은 삭제되어 있으나 댓글의 FK가 null일 경우 자체적으로 해당 데이터 삭제
    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<QnaBoard> qnaBoards = new ArrayList<>();

    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioLike> audioLikes = new ArrayList<>();

    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioFavorite> audioFavorites = new ArrayList<>();

    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<UserTerm> userTerms = new ArrayList<>();

    // enum
    public enum Role {
        USER, ADMIN
    }
}