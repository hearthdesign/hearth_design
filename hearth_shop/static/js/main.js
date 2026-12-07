// jshint esversion: 11 

// ===============================
// MAIN JAVASCRIP
// Runs after the DOM has fully loaded
// ENSURE ELEMENTS ARE AVAILABLE
// ===============================
document.addEventListener("DOMContentLoaded", () => {

    // =====================================================
    // NAVBAR: THEME SWITCHER
    // Automatically submits the form when a theme is selected
    // =====================================================
    const galleryCards = document.querySelectorAll(".gallery-card"); // Ensure this matches your CSS/HTML class
    let currentIndex = 0;
    const imagesData = [];

    // Collect data from all visible cards
    galleryCards.forEach((card, index) => {
        card.setAttribute("data-index", index);
        const img = card.querySelector("img");
        const title = card.querySelector(".print-title") ? card.querySelector(".print-title").textContent : "";
        const price = card.querySelector(".print-price") ? card.querySelector(".print-price").textContent : "";
        
        imagesData.push({
            src: img ? img.src : "",
            title: title,
            price: price
        });

        // Open modal on click
        card.addEventListener("click", (event) => {
            if (event.target.closest(".review-trigger")) {
                return;
        }

            currentIndex = index;
            openModal(imagesData[currentIndex]);
        });
    });

    const modal = document.getElementById("image-modal");
    const modalImg = modal ? modal.querySelector(".modal-image") : null;
    const modalTitle = modal ? modal.querySelector(".modal-title") : null;
    const modalPrice = modal ? modal.querySelector(".modal-price") : null;

    function openModal(data) {
        if (!modal) return;
        if (modalImg) modalImg.src = data.src;
        if (modalTitle) modalTitle.textContent = data.title;
        if (modalPrice) modalPrice.textContent = data.price;
        modal.style.display = "block"; // or your active modal class toggle
    }

    //  Next- / Previous- buttons
    const prevBtn = document.querySelector(".gallery-prev");
    const nextBtn = document.querySelector(".gallery-next");

    if (prevBtn) {
        prevBtn.addEventListener("click", () => {
            currentIndex = (currentIndex - 1 + imagesData.length) % imagesData.length;
            openModal(imagesData[currentIndex]);
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener("click", () => {
            currentIndex = (currentIndex + 1) % imagesData.length;
            openModal(imagesData[currentIndex]);
        });
    }
});
// ===============================
// NAVBAR: Theme Switcher
// Automatically submit the form
// when a new theme is selected
// ===============================

const themeForm =
    document.getElementById("theme-form");

const themeSelect =
    document.getElementById("theme-select");

if (themeSelect && themeForm) {
    themeSelect.addEventListener("change", () => {
        console.log("Theme changed:", themeSelect.value);
        console.log("Submitting to:", themeForm.action);

        // Optional reset logic if needed in future:
        // if (themeSelect.value === "") {
        //     window.location.href =
        //         themeForm.action.replace("theme-filter/", "");
        //     return;
        // }

        themeForm.submit();
    });
}

  // ===============================
  // NAVBAR: Language Switcher
  // ===============================
  const languageForm = document.getElementById("language-form");
  const languageSelect = document.getElementById("language-select");

  if (languageSelect && languageForm) {
    languageSelect.addEventListener("change", () => {
      languageForm.submit();
    });
  }

  // ===============================
  // Disable right-click
  // to deter image downloads
  // ===============================
  document.addEventListener('contextmenu', e => e.preventDefault());

  // ===============================
  // GALLERY + MODAL LOGIC
  // ===============================
  const galleryLinks = Array.from(document.querySelectorAll('.thumbnail a'));
  let currentIndex = 0;

/* ===============================================
    COLLAPSIBLE INFO SECTION (prints formats)
=============================================== */
document.querySelectorAll(".gallery-info-trigger").forEach((btn) => {
  const panelId = btn.getAttribute("aria-controls");
  const panel = panelId ? document.getElementById(panelId) : null;
  if (!panel) return;

  btn.addEventListener("click", () => {
    const isExpanded = btn.getAttribute("aria-expanded") === "true";
    const nextState = !isExpanded;
    btn.setAttribute("aria-expanded", String(nextState));
    btn.classList.toggle("is-open", nextState);
    panel.hidden = !nextState;
  });
});

// ================================================
// Attach click listeners to all gallery items
// Open modal using data attributes when available
// Fall back to visible card text if necessary
// ================================================

galleryLinks.forEach((link, index) => {

  link.addEventListener("click", function (e) {

    e.preventDefault();

    if (!this.dataset.image) {
      return;
    }

    currentIndex = index;

    // Find the surrounding gallery card
    const card = this.closest(".gallery-card");

    // Prefer data attributes.
    // If they are missing, use the visible text.
    const title =
      this.dataset.title ||
      card?.querySelector(".print-title")
        ?.textContent
        ?.trim() ||
      "";

    const price =
      this.dataset.price ||
      card?.querySelector(".print-price")
        ?.textContent
        ?.trim() ||
      "";

    openModal(
      this.dataset.image,
      this.dataset.id,
      title,
      price
    );
  });

});

  // =======================================
  // Preload Images for Smoother Navigation
  // ======================================
  const preloadImages = () => {
    galleryLinks.forEach(link => {
      if (!link.dataset.image) {
        return;
      }

      const img = new Image();
      img.src = link.dataset.image;
    });
  };
  preloadImages();

  // ========================================
  // Function to populate and show the modal
  // Safely exits if modal elements are not present
  // ========================================
  function openModal(imageUrl, productId, title, price) {
    const modal = document.getElementById("image-modal");

    if (!modal) {
      return;
    }

    modal.querySelector("#modal-image").src = imageUrl;
    modal.querySelector("#modal-title").textContent = title;

    const priceElement = modal.querySelector("#modal-price");

    if (priceElement) {
      priceElement.textContent = price || "";
    }

    const productInput = modal.querySelector("#modal-product-id");
    const quantityInput = modal.querySelector("#modal-quantity");

    if (productInput && quantityInput) {
      productInput.value = productId;
      quantityInput.value = 1;
    }

    modal.classList.add("show");
    modal.style.display = "block";
  }
  // ========================================
  // Close modal safely
  // Prevent errors on pages without a gallery modal
  // ========================================
  function closeModal() {
    const modal = document.getElementById("image-modal");

    if (!modal) {
      return;
    }

    modal.classList.remove("show");

    setTimeout(() => {
      modal.style.display = "none";
    }, 300); // match transition duration
  }


  // Close modal when clicking outside the modal content
  const modal = document.getElementById("image-modal");

  if (modal) {
    modal.addEventListener("click", function (e) {
      if (e.target === modal) {
        closeModal();
      }
    });
  }

  // Close modal when the close button is clicked
  const closeIcon = document.querySelector(".close");
  // ========================================
  // Modal Controls
  // Add listeners only when modal elements exist
  // Prevent JavaScript errors on non-gallery pages
  // ========================================
  if (closeIcon) {
    closeIcon.addEventListener("click", closeModal);
  }

  const closeBtn = document.getElementById("close-btn");

  if (closeBtn) {
    closeBtn.addEventListener("click", closeModal);
  }

  const prevBtn = document.getElementById("prev-btn");

  if (prevBtn) {
    prevBtn.addEventListener("click", showPreviousImage);
  }

  const nextBtn = document.getElementById("next-btn");

  if (nextBtn) {
    nextBtn.addEventListener("click", showNextImage);
  }

  // Function to navigate to the next image
  // Retains image, title, product ID and price
  function showNextImage() {
    if (galleryLinks.length === 0) {
      return;
    }

    currentIndex = (currentIndex + 1) % galleryLinks.length;

    const next = galleryLinks[currentIndex];

    openModal(
      next.dataset.image,
      next.dataset.id,
      next.dataset.title,
      next.dataset.price
    );
  }
  // Function to navigate to the previous image
  // Retains image, title, product ID and price
  function showPreviousImage() {
    if (galleryLinks.length === 0) {
      return;
    }

    currentIndex =
      (currentIndex - 1 + galleryLinks.length) %
      galleryLinks.length;

    const prev = galleryLinks[currentIndex];

    openModal(
      prev.dataset.image,
      prev.dataset.id,
      prev.dataset.title,
      prev.dataset.price
    );
  }

  // ====================================
  // Keyboard navigation
  // Runs only while the modal is open
  // ====================================
  document.addEventListener('keydown', (e) => {
    const modal = document.getElementById('image-modal');
    // Exit gracefully when the modal is not available
    if (!modal || modal.style.display !== 'block') {
      return;
    }

    if (e.key === 'ArrowRight') {
      showNextImage();
    } else if (e.key === 'ArrowLeft') {
      showPreviousImage();
    } else if (e.key === 'Escape') {
      closeModal();
    }
  });

/* ==========================
   REVIEW MODAL
========================== */

// ==========================
// REVIEW MODAL ELEMENTS
// ========================== 

const reviewModal =
    document.getElementById(
      "review-modal"
    );

const csrfToken =
    document.querySelector(
        'meta[name="csrf-token"]'
    )?.content || "";

const deleteMessage =
    reviewModal?.dataset.deleteConfirm ||
    "Are you sure you want to delete this review?";

const reviewTitle =
    document.getElementById(
      "review-modal-title"
    );

const reviewSubtitle =
    document.getElementById(
        "review-modal-subtitle"
    );

const reviewForm =
    document.getElementById(
      "review-form"
    );

const reviewList =
    document.getElementById(
        "review-list"
    );

const reviewCloseBtn =
    document.getElementById(
      "close-review-modal"
    );

const reviewTriggers =
    document.querySelectorAll(
      ".review-trigger"
    );

let lastFocusedElement = null;

let editingReviewId = null;

function updateStarDisplay(
    selectedValue
) {

    const stars =
        reviewForm.querySelectorAll(
            ".star-label"
        );

    stars.forEach(
        (star, index) => {

            if (
                index < selectedValue
            ) {
                star.classList.add(
                    "selected"
                );
            }

            else {

                star.classList.remove(
                    "selected"
                );
            }
        }
    );

}

reviewForm
    ?.querySelectorAll(
        '[name="rating"]'
    )
    .forEach(
        radio => {

            radio.addEventListener(
                "change",
                () => {

                    updateStarDisplay(
                        Number(radio.value)
                    );

                }
            );

        }
    );

function enterEditMode(
    reviewId,
    rating,
    comment
    ) {

    editingReviewId = reviewId;

    reviewForm.action =
    reviewForm.dataset.editUrlTemplate.replace(
        "999999",
        reviewId
    );

    const selectedRadio =
        reviewForm.querySelector(
            `[name="rating"][value="${rating}"]`
        );

    if (selectedRadio) {
        selectedRadio.checked = true;
    
        updateStarDisplay(
            Number(rating)
        );
    }

    const commentField =
        reviewForm.querySelector(
            '[name="comment"]'
        );

    if (commentField) {
        commentField.value = comment;
    }

    const submitBtn =
        reviewForm.querySelector(
            'button[type="submit"]'
        );

    if (submitBtn) {
        submitBtn.textContent =
            "Update Review";
    }

}

async function loadReviews(
    reviewsUrl
) {

    if (!reviewList) {
        return;
    }

    reviewList.innerHTML =
        "<p>Loading...</p>";

    try {
        console.log(
            "Loading reviews from:",
            reviewsUrl
        );

        const response =
            await fetch(
                reviewsUrl
            );

        console.log(
            "Response status:",
            response.status
        );


        const data =
            await response.json();

        reviewList.innerHTML = "";

        if (
            !data.reviews.length
        ) {
            reviewList.innerHTML =
                "<p>No reviews yet.</p>";

            return;
        }

        data.reviews.forEach(
            review => {
                let actions =
                    "";

                if (
                    review.can_edit
                ) {
                    actions =
                    `
                    <div class="review-actions">
                        <button
                            class="review-edit-btn"
                            data-review-id="${review.id}">
                            Edit
                        </button>

                        <button
                            class="review-delete-btn"
                            data-review-id="${review.id}">
                            Delete
                        </button>

                    </div>
                    `;

                }

                reviewList.insertAdjacentHTML(
                    "beforeend",
                    `
                    <div
                        class="review-card"
                        data-rating="${review.rating}"
                        data-comment="${review.comment}"
                    >
                        <div>
                            ${"★".repeat(review.rating)}
                        </div>
                        <p>
                            ${review.comment}
                        </p>
                        <small>
                            ${review.author}
                        </small>
                        ${actions}
                    </div>
                    `
                );
            }
        );
    }

    catch (error) {
        console.error(
            "Review loading error:",
            error
        );

        reviewList.innerHTML =
          "<p>Unable to load reviews.</p>";
    } 

}

// ==========================
//  FOCUS TRAP
// ==========================

if (reviewModal) {
  reviewModal.addEventListener(
    "keydown",
    (event) => {

        if (event.key !== "Tab") {
            return;
        }

        const focusable =
            reviewModal.querySelectorAll(
            'button, textarea, select, input:not([type="hidden"]), a[href]'
        );

        if (!focusable.length) {
            return;
      }
        const first =
            focusable[0];

        const last =
            focusable[
                focusable.length - 1
            ];

        if (
            event.shiftKey &&
            document.activeElement === first
        ) {
            event.preventDefault();
            last.focus();
        }

        else if (
            !event.shiftKey &&
            document.activeElement === last
        ) {
            event.preventDefault();
            first.focus();
        }

    }
  );
}

/* ==========================
   OPEN REVIEW MODAL
========================== */

function openReviewModal(
    trigger
) {

    if (!reviewModal ||
        !reviewForm
    ) {
        return;
    }
    const printId =
    trigger.dataset.printId;

    const printTitle =
        trigger.dataset.printTitle;

    const reviewsUrl =
        trigger.dataset.reviewsUrl;

    lastFocusedElement =
        trigger;

    reviewTitle.textContent =
        printTitle;

    reviewSubtitle.textContent =
       `Reviews for "${printTitle}"`;

    reviewForm.action =
        reviewForm.dataset.urlTemplate.replace(
            "999999",
            printId
        );
    editingReviewId = null;
    reviewForm.reset();

    updateStarDisplay(0);
    
        loadReviews(
        reviewsUrl
    );

    reviewModal.hidden = false;

    reviewModal.setAttribute(
        "aria-hidden",
        "false"
    );

    reviewModal.classList.add("show");

    document.body.classList.add(
        "modal-open"
    );

    const firstInput =
        reviewModal.querySelector(
            'input[type="radio"], textarea, button'
        );

    if (firstInput) {
        firstInput.focus();
    }
}

/* ==========================
   EDIT REVIEW MODAL
========================== */
document.addEventListener(
    "click",
    (event) => {

        const editBtn =
            event.target.closest(
                ".review-edit-btn"
            );

        if (!editBtn) {
            return;
        }

        const reviewCard =
            editBtn.closest(
                ".review-card"
            );

        enterEditMode(
            editBtn.dataset.reviewId,
            reviewCard.dataset.rating,
            reviewCard.dataset.comment
        );

    }
);

/* ==========================
   DELETE REVIEW MODAL
========================== */

document.addEventListener(
    "click",
    (event) => {

        const deleteBtn =
            event.target.closest(
                ".review-delete-btn"
            );

        if (!deleteBtn) {
            return;
        }

        if (
            !window.confirm(
                deleteMessage
            )
        ) {
            return;
        }

        const reviewId =
            deleteBtn.dataset.reviewId;

        const form =
            document.createElement(
                "form"
            );

        form.method = "POST";

        form.action =
            reviewForm.dataset.deleteUrlTemplate.replace(
              "999999",
              reviewId
          );

        const csrfInput =
            document.createElement(
                "input"
            );

        csrfInput.type = "hidden";

        csrfInput.name =
            "csrfmiddlewaretoken";

        csrfInput.value =
            csrfToken;

        form.appendChild(
            csrfInput
        );

        document.body.appendChild(
            form
        );

        form.submit();

    }
);

/* ==========================
   CLOSE REVIEW MODAL
========================== */

function closeReviewModal() {

    if (!reviewModal) {
        return;
    }

    reviewModal.classList.remove(
        "show"
    );

    reviewModal.hidden = true;

    reviewModal.setAttribute(
        "aria-hidden",
        "true"
    );

    document.body.classList.remove(
        "modal-open"
    );

    if (
      lastFocusedElement &&
      document.contains(lastFocusedElement)
    ) {
      lastFocusedElement.focus();
    }
}

/* =====================================
   REVIEW BUTTONS
===================================== */

reviewTriggers.forEach(
    (trigger) => {

        trigger.addEventListener(
            "click",
            () => {
                openReviewModal(
                    trigger
                );
            }
        );

    }
)

/* ==========================
   CLOSE BUTTON
========================== */

if (reviewCloseBtn) {

    reviewCloseBtn.addEventListener(
        "click",
        closeReviewModal
    );

}

/* ==========================
   CLICK OUTSIDE TO CLOSE
========================== */

if (reviewModal) {

    reviewModal.addEventListener(
        "click",
        (event) => {

            if (
                event.target === reviewModal
            ) {
                closeReviewModal();
            }
        }
    );
}

/* ==========================
   ESC KEY SUPPORT
========================== */

document.addEventListener(
    "keydown",
    (event) => {

        if (
            !reviewModal ||
            reviewModal.hidden
        ) {
            return;
        }

        if (
            event.key === "Escape"
        ) {
            closeReviewModal();
        }
    }
);

// ====================================
// BACK TO THE TOP BUTTON
// ====================================
document.addEventListener('DOMContentLoaded', () => {
    const backToTopBtn = document.getElementById('back-to-top');
    if (!backToTopBtn) return;

    window.addEventListener('scroll', () => {
        // Total scrollable height minus the viewport height
        const scrollableHeight = document.documentElement.scrollHeight - window.innerHeight;
        const currentScroll = window.scrollY;

        // Show button when the user is within 100px of the bottom of the page
        if (currentScroll >= scrollableHeight - 100) {
            backToTopBtn.classList.add('show');
        } else {
            backToTopBtn.classList.remove('show');
        }
    });

    // Smooth scroll back to top when clicked
    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
});

function initAboutHearthToggle() {
  const toggleBtn = document.getElementById("about-hearth-toggle");
  const panel = document.getElementById("about-hearth-panel");

  if (!toggleBtn || !panel) return;

  toggleBtn.addEventListener("click", () => {
    const isExpanded = toggleBtn.getAttribute("aria-expanded") === "true";
    const nextExpanded = !isExpanded;

    toggleBtn.setAttribute("aria-expanded", String(nextExpanded));
    toggleBtn.classList.toggle("is-open", nextExpanded);
    panel.hidden = !nextExpanded;
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initAboutHearthToggle);
} else {
  initAboutHearthToggle();
}