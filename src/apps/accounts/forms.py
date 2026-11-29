import re
from django import forms
from src.utils import (
    DayType, 
    TimeSlot, 
    RelationshipType,
    DAY_LABELS_KAA,
    RELATIONSHIP_LABELS_KAA
)

from src.apps.academy.models import TelegramGroup

PHONE_RE = re.compile(r"^\+998\d{9}$")


class StudentRegisterForm(forms.Form):
    days = forms.ChoiceField(
        label="Sabaq kúnleri", 
        choices=[(k, DAY_LABELS_KAA[k]) for k in DayType.values],
    )
    time = forms.ChoiceField(label="Sabaq waqti", choices=TimeSlot.choices)
    full_name = forms.CharField(label="Toliq ati", max_length=150, widget=forms.TextInput(attrs={"placeholder": "Berdibayev Baxtiyar"}))
    github_username = forms.CharField(label="GitHub", max_length=39, widget=forms.TextInput(attrs={"placeholder": "Username"}))

    relationship = forms.ChoiceField(label="Kim?", choices=[(k, RELATIONSHIP_LABELS_KAA[k]) for k in RelationshipType.values])
    parent_name = forms.CharField(label="Ati", max_length=100)
    parent_phone = forms.CharField(
        label="Telefon", 
        max_length=13, 
        widget=forms.TextInput(
            attrs={
                "type": "tel",
                "placeholder": "+998901234567"
            }
        )
    )


    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        parts = name.split(" ")

        if len(parts) < 2:
            raise forms.ValidationError("At hám familiyani kirgiziń (keminde 2 sóz).")

        if any(len(p) < 4 for p in parts):
            raise forms.ValidationError("Hárbir sóz keminde 4 háripten ibarat bolsin.")

        if not all(re.fullmatch(r"[^\W\d_]+(?:['’`ʻ-][^\W\d_]+)*", p) for p in parts):
            raise forms.ValidationError("At hám familiyada sanlar hám belgiler bolmawi kerek.")
        
        return name.title()
    

    def clean(self):
        cleaned = super().clean()
        days, time = cleaned.get("days"), cleaned.get("time")
        if days and time:
            group = TelegramGroup.objects.filter(days=days, time=time).first()
            if not group:
                self.add_error("time", "Bul kún hám waqitta topar joq.")
            elif group.is_full:
                self.add_error("time", "Bul topar tolǵan, basqa waqitti tańlań.")
            else:
                cleaned['group'] = group
        return cleaned