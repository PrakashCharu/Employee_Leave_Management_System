
const csrfToken = document.querySelector(
    'meta[name="csrf-token"]'
).content;


// -------------------- Create leave request --------------------

const leaveForm = document.getElementById("create-leave-form");

if (leaveForm) {

    leaveForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const message = document.getElementById(
            "leave-form-message"
        );

        const formData = new FormData(leaveForm);

        const data = {
            leave_type: formData.get("leave_type"),
            start_date: formData.get("start_date"),
            end_date: formData.get("end_date"),
            reason: formData.get("reason")
        };

        try {

            const response = await fetch("/client-api/leaves", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            message.textContent = result.message;

            if (response.ok) {
                message.style.color = "green";
                leaveForm.reset();

                setTimeout(() => {
                    window.location.reload();
                }, 1000);

            } else {
                message.style.color = "red";
            }

        } catch (error) {

            message.textContent = "Unable to submit leave request.";
            message.style.color = "red";

        }

    });

}


// -------------------- Admin approve / reject --------------------

const decisionButtons = document.querySelectorAll(
    ".decision-button"
);

decisionButtons.forEach(button => {

    button.addEventListener("click", async function() {

        const leaveId = this.dataset.id;
        const status = this.dataset.status;

        const confirmed = confirm(
            `Are you sure you want to ${status.toLowerCase()} this request?`
        );

        if (!confirmed) {
            return;
        }

        const adminComment = prompt(
            "Enter an optional comment:"
        );

        if (adminComment === null) {
            return;
        }

        try {

            const response = await fetch(
                `/client-api/leaves/${leaveId}/decision`,
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken
                    },
                    body: JSON.stringify({
                        status: status,
                        admin_comment: adminComment
                    })
                }
            );

            const result = await response.json();

            if (response.ok) {
                alert(result.message);
                window.location.reload();
            } else {
                alert(result.message);
            }

        } catch (error) {

            alert("Unable to process the leave decision.");

        }

    });

});


// Edit an existing pending leave request
document.addEventListener("click", async function (event) {
    const editButton = event.target.closest(".edit-leave-button");

    if (!editButton) return;

    const leaveId = editButton.dataset.id;

    const leaveType = prompt("Enter leave type:", editButton.dataset.type);
    if (leaveType === null) return;

    const startDate = prompt("Enter start date (YYYY-MM-DD):", editButton.dataset.start);
    if (startDate === null) return;

    const endDate = prompt("Enter end date (YYYY-MM-DD):", editButton.dataset.end);
    if (endDate === null) return;

    const reason = prompt("Enter reason:", editButton.dataset.reason);
    if (reason === null) return;

    const payload = {
        leave_type: leaveType.trim(),
        start_date: startDate.trim(),
        end_date: endDate.trim(),
        reason: reason.trim()
    };

    try {
        const response = await fetch(`/client-api/leaves/${leaveId}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (!response.ok) {
            alert(result.message || "Unable to update leave request.");
            return;
        }

        alert("Leave request updated successfully.");
        window.location.reload();

    } catch (error) {
        alert("Unable to connect to the server.");
    }
});


// Cancel an existing pending leave request
document.addEventListener("click", async function (event) {
    const cancelButton = event.target.closest(".cancel-leave-button");

    if (!cancelButton) return;

    if (!confirm("Are you sure you want to cancel this leave request?")) {
        return;
    }

    const leaveId = cancelButton.dataset.id;

    try {
        const response = await fetch(`/client-api/leaves/${leaveId}`, {
            method: "DELETE",
            headers: {
                "X-CSRFToken": csrfToken
            }
        });

        const result = await response.json();

        if (!response.ok) {
            alert(result.message || "Unable to cancel leave request.");
            return;
        }

        alert("Leave request cancelled successfully.");
        window.location.reload();

    } catch (error) {
        alert("Unable to connect to the server.");
    }
});
