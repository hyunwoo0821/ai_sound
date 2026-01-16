package com.ucs.audio.domain;

import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "UCS_CATEGORY")
public class UcsCategory {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "UCS_CATEGORY_ID")
    private Long id;

    @Column(name = "UCS_CATEGORY", length = 100)
    private String category;

    @Column(name = "UCS_SUB_CATEGORY", length = 100)
    private String subCategory;

    @Column(name = "UCS_CAT_ID", length = 100)
    private String catId;

    @Column(name = "UCS_CAT_SHORT", length = 100)
    private String catShort;

    @Column(name = "EXPLANATIONS", length = 4000)
    private String explanations;

    @Column(name = "SYNONYMS", length = 4000)
    private String synonyms;

    @Column(name = "UCS_VERSION", length = 4000)
    private String version;

    // 관계들
    @OneToMany(mappedBy = "ucsCategory")
    private List<Audio> audios = new ArrayList<>();
}