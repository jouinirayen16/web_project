import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('EntrepriseApp', '0002_alter_entreprise_adresse_and_more'),
        ('ExpeditionsApp', '0002_alter_expedition_poids_kg_alter_expedition_statut'),
    ]

    operations = [
        migrations.AlterField(
            model_name='expedition',
            name='entreprise',
            field=models.ForeignKey(limit_choices_to={'type_entreprise': 'chargeur'}, on_delete=django.db.models.deletion.CASCADE, related_name='expeditions', to='EntrepriseApp.entreprise'),
        ),
    ]
