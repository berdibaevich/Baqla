import re
from django import forms
from src.utils import (
    DayType, 
    TimeSlot, 
    RelationshipType,
    DAY_LABELS_KAA,
    RELATIONSHIP_LABELS_KAA
)

from src.apps.academy.models import TelegramGroup, Student


NAME_PART_RE = re.compile(r"[^\W\d_]+(?:['’`ʻ-][^\W\d_]+)*")


class StudentRegisterForm(forms.Form):
    ERR_GROUP_FULL = "Bul topar tolǵan, basqa waqitti tańlań."
    ERR_GITHUB_TAKEN = "GitHub username bánt."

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

        if not all(NAME_PART_RE.fullmatch(p) for p in parts):
            raise forms.ValidationError("At hám familiyada sanlar hám belgiler bolmawi kerek.")
        
        return name.title()


    def clean_github_username(self):
        u = self.cleaned_data["github_username"].strip().lstrip("@").lower()
        if not u:
            raise forms.ValidationError("GitHub username kirgiziń.")
        if Student.objects.filter(github_username=u).exists():
            raise forms.ValidationError(self.ERR_GITHUB_TAKEN)
        return u


    def clean_parent_name(self):
        name = " ".join(self.cleaned_data['parent_name'].split())
        if len(name) < 3:
            raise forms.ValidationError("Ata-ana ati júdá qisqa.")

        if not all(NAME_PART_RE.fullmatch(ch) for ch in name):
            raise forms.ValidationError("Ata-ana atinda san hám belgiler bolmawi kerek.")
        return name.title()


    def clean_parent_phone(self):
        digits = re.sub(r"\D", "", self.cleaned_data["parent_phone"])
        if len(digits) == 9:
            digits = "998" + digits
        if not re.fullmatch(r"998\d{9}", digits):
            raise forms.ValidationError("Telefon nomeri +998XXXXXXXXX kórinisinde bolsin.")
        return "+" + digits
    

    def clean(self):
        cleaned = super().clean()
        days, time = cleaned.get("days"), cleaned.get("time")
        if days and time:
            group = TelegramGroup.objects.filter(days=days, time=time).first()
            if not group:
                self.add_error("time", "Bul kún hám waqitta topar joq.")
            elif group.is_full:
                self.add_error("time", self.ERR_GROUP_FULL)
            else:
                cleaned['group'] = group
        return cleaned