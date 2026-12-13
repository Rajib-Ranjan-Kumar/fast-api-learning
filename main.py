
from fastapi import FastAPI, Path, HTTPException, Query
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal,Optional
import json
from fastapi.responses import JSONResponse
app = FastAPI()


# Pydantic Model
class Patient(BaseModel):
    id: Annotated[
        str,
        Field(..., description="ID of the patient", examples=["P001"])
    ]
    name: Annotated[
        str,
        Field(..., description="Name of the patient")
    ]
    city: Annotated[
        str,
        Field(..., description="City where the patient lives")
    ]
    age: Annotated[
        int,
        Field(..., gt=0, description="Age of the patient")
    ]
    gender: Annotated[
        Literal["Male", "Female", "Other"],
        Field(..., description="Gender of the patient")
    ]
    height: Annotated[
        float,
        Field(..., gt=0, description="Height in meters")
    ]
    weight: Annotated[
        float,
        Field(..., gt=0, description="Weight in kilograms")
    ]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "UnderWeight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "OverWeight"
        else:
            return "Obese"


# Load JSON data
def load_data():
    with open("patients.json", "r") as f:
        return json.load(f)


# Save JSON data
def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f, indent=4)


# Home endpoint
@app.get("/")
def show():
    return {"message": "Hello world"}


# About endpoint
@app.get("/about")
def about():
    return {"message": "I am a B.Tech student"}


# View all patients
@app.get("/view")
def view():
    return load_data()


# Get a specific patient
@app.get("/patient/{patient_id}")
def get_patient(
    patient_id: str = Path(
        ...,
        description="Get specific patient's details",
        examples=["P001"]
    )
):
    data = load_data()

    if patient_id in data:
        return data[patient_id]

    raise HTTPException(
        status_code=404,
        detail="Patient not found"
    )


# Sort patients
@app.get("/sort")
def sort_patients(
    sort_by: str = Query(
        ...,
        description="Sort by height, weight, or bmi",
        examples=["height"]
    ),
    order: str = Query(
        "asc",
        description="Sort in ascending or descending order",
        examples=["asc"]
    )
):
    data = load_data()

    valid_fields = ["height", "weight", "bmi"]

    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Choose a valid field: {valid_fields}"
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Order must be 'asc' or 'desc'"
        )

    reverse_order = order == "desc"

    def sort_key(patient):
        if sort_by == "bmi":
            return round(
                patient["weight"] / (patient["height"] ** 2), 2
            )

        return patient[sort_by]

    sorted_data = sorted(
        data.values(),
        key=sort_key,
        reverse=reverse_order
    )

    return sorted_data


# Create a new patient
@app.post("/create", status_code=201)
def create_patient(patient: Patient):
    data = load_data()

    if patient.id in data:
        raise HTTPException(
            status_code=400,
            detail="Patient already exists"
        )

    data[patient.id] = patient.model_dump()

    save_data(data)

    return {
        "message": "Patient created successfully",
        "patient": data[patient.id]
    }
class UpdatePatient(BaseModel):
        name: Annotated[
            Optional[str],
            Field(default=None, description="Name of the patient")
        ]
        city: Annotated[
           Optional[str],
            Field(default=None, description="City where the patient lives")
        ]
        age: Annotated[
            Optional[int],
            Field(default=None, gt=0, description="Age of the patient")
        ]
        gender: Annotated[
            Optional[Literal["Male", "Female", "Other"]],
            Field(default=None, description="Gender of the patient")
        ]
        height: Annotated[
            Optional[float],
            Field(default=None, gt=0, description="Height in meters")
        ]
        weight: Annotated[
           Optional[float],
            Field(default=None, gt=0, description="Weight in kilograms")
        ]
    

@app.put("/edit/{pateint_id}")
def update_patient(patient_id:str,update_patient:UpdatePatient):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient not found")

    existing_patient=data[patient_id]

    new_info=update_patient.model_dump(exclude_unset=True)

    for key,value in new_info.items():
        existing_patient[key]=value

    existing_patient['id']=patient_id

    new_info=Patient(**existing_patient)

    existing_patient=new_info.model_dump(exclude='id')

    data[patient_id]=existing_patient

    save_data(data)

    return JSONResponse(status_code=200,content={'message':"patient updated"})


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404 ,detail="patient not found to delete")

    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200,content={'message':'patient deleted successfully'})

    

    

