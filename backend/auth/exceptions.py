from fastapi import HTTPException, status

SESSION_NOT_FOUND_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Your session has expired or is invalid. Please log in again to continue."
)

# 1. No contact information found
NO_CONTACT_EXCEPTION = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="No contact information found for this user. Please ensure you've entered your phone number or email correctly and try again."
)

# 2. Invalid authentication step
INVALID_AUTH_STEP_EXCEPTION = HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Invalid authentication step. Please follow the correct flow. You might be trying to skip or repeat a step."
)

# 3. Authentication step already passed
STEP_ALREADY_PASSED_EXCEPTION = HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="This authentication step has already been completed. Please continue to the next step or restart the process if needed."
)
