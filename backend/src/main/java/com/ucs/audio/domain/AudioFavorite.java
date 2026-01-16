package com.ucs.audio.domain;

import com.ucs.user.domain.User;
import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import java.time.LocalDate;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "AUDIO_FAVORITE")
public class AudioFavorite {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "AUDIO_FAVORITE_ID")
    private Long id;

    @CreationTimestamp
    private LocalDate createAt;

    // 관계들
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "AUDIO_ID", nullable = false)
    private Audio audio;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "USER_ID", nullable = false)
    private User user;
}