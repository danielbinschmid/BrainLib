<template>
    <div>
        <v-card 
            v-for="property, idx in properties" :key="idx" 
            class="mb-3 mx-3"
        >
            <v-container>
                <v-row>
                    <v-flex
                        grow
                        class="mx-3 d-flex flex-nowrap"
                        style="max-width: calc(100% - 85px)"
                    >
                        <v-text-field
                            label="name"
                            requiered
                            v-model="property.name"
                        />
                    </v-flex>
                    <v-flex shrink class="mx-3 mt-4 d-flex flex-nowrap">
                        <v-btn
                            icon
                            @click="deleteProperty(idx)"
                            title="Delete"
                        >
                            <v-icon color="red"> mdi-delete </v-icon>
                        </v-btn>
                    </v-flex>
                </v-row>
                <v-select
                    v-model="property.type"
                    placeholder="type"
                    :items="typeNames"
                />
                <v-text-field
                    label="default value"
                    v-model="property.defaultValue"
                />
            </v-container>
        </v-card>
        <v-btn
            title="Add variable"
            icon
            large
            @click="addProperty"
        >
            <v-icon>
                mdi-plus
            </v-icon>
        </v-btn>
    </div>
</template>

<script lang="ts">
import { Component, Prop, Vue, Watch } from "vue-property-decorator";
import { ConfigType, ConfigVariables } from "@/data/AdapterData";

@Component({})
export default class SchemaSelectOption extends Vue {

    @Prop()
    variables!: ConfigVariables

    properties: ConfigProperty[] = [];

    @Watch("variables", {deep: true}) 
    variablesChanged(): void {
        const properties = [];
        for (const name in this.variables) {
            properties.push({
                name: name,
                type: this.variables[name].type,
                defaultValue: this.variables[name].defaultValue
            });
        }
        this.properties = properties;
    }

    @Watch("properties", {deep: true}) 
    propertiesChanged(): void {
        const vars: ConfigVariables = {};
        for (const configProperty of this.properties) {
            vars[configProperty.name] = {
                type: configProperty.type,
                defaultValue: configProperty.defaultValue
            };
        }
        this.$emit("variablesChanged", vars);
    }

    created(): void {
        this.variablesChanged();
    }

    addProperty(): void {
        this.properties.push({
            name: "",
            type: ConfigType.STRING,
            defaultValue: ""
        });
    }

    deleteProperty(index: number): void {
        this.properties.splice(index, 1)
    }

    get typeNames(): string[] {
        return Object.values(ConfigType);
    }
}

interface ConfigProperty {
    name: string,
    type: ConfigType, 
    defaultValue: string
}
</script>
<style>
.no-underline .v-text-field__details {
    display: none;
}
.no-underline {
    margin-top: 0 !important;
}
</style>