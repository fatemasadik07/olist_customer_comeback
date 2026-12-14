
import streamlit as st
import requests


# --------------------------------------------------
# 1. Page Configuration
# --------------------------------------------------

st.title("Customer Comeback Prediction")

st.markdown("""
Enter the customer's information below to predict
whether they are likely to make another purchase.
""")

API_URL = "http://127.0.0.1:8000/predict"


# --------------------------------------------------
# 2. Customer Input Form
# --------------------------------------------------

st.subheader("Customer Information")

with st.form("customer_prediction_form"):

    col1, col2 = st.columns(2)

    with col1:
        total_orders = st.number_input(
            "Total Orders",
            min_value=0.0,
            value=1.0,
            step=1.0
        )

        delivered_orders = st.number_input(
            "Delivered Orders",
            min_value=0.0,
            value=1.0,
            step=1.0
        )

        canceled_orders = st.number_input(
            "Canceled Orders",
            min_value=0.0,
            value=0.0,
            step=1.0
        )

    with col2:
        recency = st.number_input(
            "Recency (Days)",
            min_value=0.0,
            value=30.0,
            step=1.0
        )

        total_spending = st.number_input(
            "Total Spending (R$)",
            min_value=0.0,
            value=100.0,
            step=10.0
        )

        avg_order_value = st.number_input(
            "Average Order Value (R$)",
            min_value=0.0,
            value=100.0,
            step=10.0
        )

    submitted = st.form_submit_button(
        "Predict Customer Comeback",
        use_container_width=True
    )


# --------------------------------------------------
# 3. Send Request to FastAPI
# --------------------------------------------------

if submitted:

    if delivered_orders + canceled_orders > total_orders:
        st.error(
            "Delivered and canceled orders cannot exceed total orders."
        )

    else:

        customer_data = {
            "total_orders": total_orders,
            "delivered_orders": delivered_orders,
            "canceled_orders": canceled_orders,
            "recency": recency,
            "total_spending": total_spending,
            "avg_order_value": avg_order_value
        }

        try:

            with st.spinner("Analyzing customer information..."):

                response = requests.post(
                    API_URL,
                    json=customer_data,
                    timeout=30
                )

            if response.status_code == 200:

                result = response.json()

                prediction = result["prediction"]
                prediction_label = result["prediction_label"]
                probability = result["comeback_probability"]
                threshold = result["threshold"]
                model_name = result["model_name"]

                # ----------------------------------
                # 4. Display Prediction Results
                # ----------------------------------

                st.divider()

                st.subheader("Prediction Results")

                if prediction == 1:
                    st.success(
                        f"Customer is {prediction_label}!"
                    )
                else:
                    st.warning(
                        f"Customer is {prediction_label}."
                    )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Comeback Probability",
                        f"{probability * 100:.2f}%"
                    )

                with col2:
                    st.metric(
                        "Decision Threshold",
                        f"{threshold * 100:.2f}%"
                    )

                st.progress(
                    min(max(probability, 0.0), 1.0)
                )

                st.divider()

                st.subheader("Model Information")

                st.write(f"**Model:** {model_name}")

                st.write(
                    f"**Prediction:** {prediction_label}"
                )

                st.write(
                    f"**Threshold:** {threshold}"
                )

            else:
                st.error(
                    f"API Error ({response.status_code}): "
                    f"{response.text}"
                )

        except requests.exceptions.ConnectionError:

            st.error(
                "Could not connect to the API. "
                "Make sure FastAPI is running on port 8000."
            )

        except requests.exceptions.Timeout:

            st.error(
                "The prediction request timed out. Please try again."
            )

        except requests.exceptions.RequestException as error:

            st.error(f"Request failed: {error}")
