---
auto_execution_mode: CASCADE_COMMANDS_AUTO_EXECUTION_UNSPECIFIED
description: ""
---
```markdown
# Android Data Layer Creation Rules (euc/euc-app-android)

This document outlines the rules, conventions, and locations for creating components in the data layer of the Android application, based on the analysis of `GetNewRequestReferralAptUseCase` and related files.

## I. Overall Architecture Flow

The typical flow for data retrieval is:

`ViewModel/UI Layer` -> `UseCase` -> `Repository` -> `API Service (Retrofit)` -> `Network`

Data models (DTOs) are used to represent the data at various stages, primarily between the API service and the repository/use case.

## II. Use Cases

*   **Purpose**: Encapsulate a single business operation or action. They orchestrate data flow from repositories and apply any specific business logic if needed (though often they are simple pass-throughs to repositories).
*   **Location**: `app/src/main/java/cz/canadian/my/app/data/usecase/`
*   **Naming Convention**: `VerbNounUseCase.kt` (e.g., `GetNewRequestReferralAptUseCase.kt`).
*   **Structure**:
    *   Typically a class with dependencies (usually repositories) injected via the constructor.
    *   Exposes a single `suspend operator fun invoke(...)` method. This allows the use case to be called like a function.
    *   Parameters for `invoke` can include flags like `forced: Boolean` to control caching behavior, which are then passed down to the repository.
*   **Example Snippet** (`GetNewRequestReferralAptUseCase.kt`):
    ```kotlin
    class GetNewRequestReferralAptUseCase(
        private val repository: GetNewRequestReferralAptRepository
    ) {
        suspend operator fun invoke(forced: Boolean = false): NewRequestAppointmentResponse {
            return repository.getNewRequestReferralApt(forced)
        }
    }
    ```
*   **Return Type**: Usually a data model representing the result of the operation (e.g., `NewRequestAppointmentResponse`).

## III. Repositories

*   **Purpose**: Manage data operations. They abstract the data sources (network, cache, database) from the use cases. Often utilize the Store4 library for caching and data stream management.
*   **Location**: `app/src/main/java/cz/canadian/my/app/domain/repository2/` (for Store4 based repositories) or `app/src/main/java/cz/canadian/my/app/domain/repository/`.
*   **Naming Convention**: `VerbNounRepository.kt` or `EntityNameRepository.kt` (e.g., `GetNewRequestReferralAptRepository.kt`).
*   **Structure (Store4 based)**:
    *   Inherits from `BaseStoreRepository<Key, OutputType>`.
    *   Requires `AppContext` as a constructor parameter to access shared resources like the API service.
    *   Defines a `StoreKey` (e.g., `NewRequestReferralAptStoreKey`) for Store4.
    *   Implements a `fetcher` that defines how to get fresh data, typically by calling an API service method (e.g., `appContext.api.getNewRequestReferralApt()`). The fetcher usually returns `okio.BufferedSource` if `BaseStoreRepository` handles parsing.
    *   Provides public `suspend fun` methods (e.g., `getNewRequestReferralApt(forced: Boolean = false)`) that call the underlying `get(StoreKey, forced)` method from `BaseStoreRepository`.
*   **Example Snippet** (`GetNewRequestReferralAptRepository.kt`):
    ```kotlin
    class GetNewRequestReferralAptRepository(appContext: AppContext) : 
        BaseStoreRepository<NewRequestReferralAptStoreKey, NewRequestAppointmentResponse>(appContext, NewRequestAppointmentResponse::class) {
        
        override val fetcher: Fetcher<NewRequestReferralAptStoreKey, BufferedSource> = 
            Fetcher.of { appContext.api.getNewRequestReferralApt() }

        suspend fun getNewRequestReferralApt(forced: Boolean = false): NewRequestAppointmentResponse {
            return get(NewRequestReferralAptStoreKey(), forced)
        }
    }
    ```

## IV. API Service Definitions (Retrofit Interfaces)

*   **Purpose**: Define the HTTP API endpoints using Retrofit annotations.
*   **Location**: `app/src/main/java/cz/canadian/my/app/data/network/` (e.g., `MyCanadianApi.kt`).
*   **Naming Convention**: Typically a single interface like `MyCanadianApi.kt` aggregates many endpoints. `EucApiService.kt` provides more generic HTTP methods.
*   **Structure**:
    *   An interface annotated with Retrofit HTTP method annotations (`@GET`, `@POST`, `@PUT`, `@DELETE`, etc.).
    *   Methods are `suspend` functions.
    *   If used with `BaseStoreRepository` and its default parsing, methods should return `okio.BufferedSource`.
    *   Parameters can include `@Path`, `@Query`, `@Body`, `@Part`, etc.
*   **Example Snippet** (from `MyCanadianApi.kt` for the analyzed flow):
    ```kotlin
    interface MyCanadianApi {
        // ... other endpoints ...

        @GET("resources/appointment/activityRelated/RequestForReferral")
        suspend fun getNewRequestReferralApt(): BufferedSource

        // ... other endpoints ...
    }
    ```
*   **`AppContext` Role**: `AppContext` provides access to the configured Retrofit API service instance (e.g., `appContext.api` which is an instance of `MyCanadianApi`).

## V. Model Classes (Data Transfer Objects - DTOs)

*   **Purpose**: Represent the structure of data, especially for API request and response bodies.
*   **Location**: `app/src/main/java/cz/canadian/my/app/data/network/model/`
*   **Naming Convention**: Descriptive names, often ending with `Response`, `Request`, or `Item` (e.g., `NewRequestAppointmentResponse.kt`, `NewRequestAppointmentItem.kt`, `CardListResponse.kt`).
*   **Structure**:
    *   Simple Kotlin `data class`.
    *   **IMPORTANT**: **No field-level annotations** (e.g., `@com.squareup.moshi.Json`). The project relies on direct name matching between JSON keys and Kotlin property names, or a globally configured naming strategy in the serialization library (e.g., Moshi).
        *   Example of a class following this rule (`CardListResponse.kt`):
            ```kotlin
            data class CardListResponse(
                val count: Int = 0,
                val items: List<CreditCard> = listOf()
            )
            ```
        *   Files like `NewRequestAppointmentResponse.kt` and `NewRequestAppointmentItem.kt` currently use `@Json` annotations but should be considered exceptions or older patterns. New models should follow the no-annotation rule.
    
    ```

## VI. Dependency Injection (Koin)

*   **Purpose**: Manage dependencies between different layers of the application, ensuring components are correctly instantiated and provided where needed.
*   **Location**:
    *   Repository Modules: `app/src/main/java/cz/canadian/my/app/common/di/RepositoryModule.kt`
    *   UseCase Modules: `app/src/main/java/cz/canadian/my/app/common/di/UseCaseModule.kt`
*   **Structure**:
    *   Modules are defined as `val moduleName = module { ... }`.
    *   Dependencies are typically registered as singletons using `singleOf(::ClassName)` for constructor injection.
    *   Ensure necessary imports for the classes being registered are added to the module file.
*   **Example Snippet** (Adding to `RepositoryModule.kt`):
    ```kotlin
    // Add import for the new repository
    import cz.canadian.my.app.domain.repository.CreateNewRequestRepository

    val repositoryModule = module {
        // ... other repositories ...
        singleOf(::CreateNewRequestRepository)
    }
    ```
*   **Example Snippet** (Adding to `UseCaseModule.kt`):
    ```kotlin
    // Add import for the new use case
    import cz.canadian.my.app.data.usecase.CreateNewRequestUseCase

    val useCaseModule = module {
        // ... other use cases ...
        singleOf(::CreateNewRequestUseCase)
    }
    ```

## VII. Key File Locations Summary

*   **Use Cases**: `app/src/main/java/cz/canadian/my/app/data/usecase/`
*   **Repositories**: `app/src/main/java/cz/canadian/my/app/domain/repository2/` (Store4) or `.../domain/repository/`
*   **API Definitions**: `app/src/main/java/cz/canadian/my/app/data/network/` (e.g., `MyCanadianApi.kt`)
*   **Model Classes**: `app/src/main/java/cz/canadian/my/app/data/network/model/`
*   **AppContext**: `app/src/main/java/cz/canadian/my/app/common/AppContext.kt`
*   **Koin Modules**:
    *   `app/src/main/java/cz/canadian/my/app/common/di/RepositoryModule.kt`
    *   `app/src/main/java/cz/canadian/my/app/common/di/UseCaseModule.kt`

By following these rules and conventions, new data layer components can be created consistently and autonomously.
```